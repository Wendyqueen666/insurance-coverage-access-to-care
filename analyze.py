"""Survey-weighted analysis of insurance and cost-related unmet need, BRFSS 2024.
Dependencies: numpy pandas scipy matplotlib. Run prepare.py before this script.
Uses all 49 reporting states + DC; excludes territories. Observational association.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from scipy.stats import norm,t as student_t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;R=P/'raw';O=P/'results'
raw=pd.read_csv(R/'selected_variables.csv.gz');FLOW=[{'step':'Raw public-use file','N':len(raw)}]
d=raw[raw._STATE.between(1,56)].copy();FLOW.append({'step':'49 reporting states + DC, territories excluded','N':len(d)})
assert d._STATE.nunique()==50 and 47 not in set(d._STATE)
# All design records remain available for domain variances, even when analysis
# variables are incomplete. PSI identifiers are unique within state/stratum.
assert not d.duplicated(['_STATE','_STSTR','_PSU']).any(), 'Implement repeated-PSU aggregation before fitting'
h,_=pd.factorize(pd.MultiIndex.from_frame(d[['_STATE','_STSTR']]),sort=True);d['_H']=h
NH=np.bincount(h);H=len(NH);DF=len(d)-H
LONELY=int((NH==1).sum())
print('Design:',len(d),'PSU,',H,'strata,',LONELY,'singleton strata; average-stratum variance imputation',flush=True)

def survey_cov(scores,hcodes):
 """With-replacement Taylor PSU covariance, using full-domain PSU counts.
 All PSU are one respondent in this public file; inactive PSU contribute zero.
 """
 scores=np.asarray(scores);scores=scores[:,None] if scores.ndim==1 else scores
 sums=np.zeros((H,scores.shape[1]));np.add.at(sums,hcodes,scores)
 valid=NH>1
 factors=np.zeros(len(hcodes));keep=valid[hcodes];factors[keep]=NH[hcodes[keep]]/(NH[hcodes[keep]]-1)
 cov=scores.T@(scores*factors[:,None]) - sums[valid].T@(sums[valid]/(NH[valid]-1)[:,None])
 # Impute the average estimable stratum variance for each singleton stratum.
 cov *= H/valid.sum()
 return (cov+cov.T)/2

def yn(x,yes=(1,),no=(2,)):
 return pd.Series(np.where(x.isin(yes),1.,np.where(x.isin(no),0.,np.nan)),index=x.index)
d['uninsured']=yn(d._HLTHPL2,(2,),(1,));d['cost_barrier']=yn(d.MEDCOST1)
d['no_provider']=yn(d.PERSDOC3,(3,),(1,2))
d['no_annual_checkup']=yn(d.CHECKUP1,(2,3,4,8),(1,))
d['sex']=d.SEXVAR.where(d.SEXVAR.isin([1,2]))
d['age']=d._AGEG5YR.where(d._AGEG5YR.between(1,13))
d['race']=d._RACEGR3.where(d._RACEGR3.between(1,5))
d['income']=d.INCOME3.where(d.INCOME3.between(1,11))
d['education']=pd.cut(d.EDUCA.where(d.EDUCA.between(1,6)),[0,3,4,5,6],labels=[1,2,3,4]).astype(float)
d['employment']=d.EMPLOY1.map({1:1,2:1,3:2,4:2,5:3,6:3,7:4,8:5})
d['state']=d._STATE
# Six condition groups. Positive if any confirmed; negative only if all groups
# have complete negative responses. Pregnancy-only/borderline diabetes excluded.
cardio=pd.concat([yn(d[x]) for x in ['CVDINFR4','CVDCRHD4','CVDSTRK3']],axis=1)
cv=np.where((cardio==1).any(axis=1),1.,np.where(cardio.notna().all(axis=1),0.,np.nan))
asthma=pd.Series(np.where(d.ASTHMA3==2,0.,np.where((d.ASTHMA3==1)&(d.ASTHNOW==1),1.,np.where((d.ASTHMA3==1)&(d.ASTHNOW==2),0.,np.nan))),index=d.index)
conds=pd.DataFrame({'diabetes':yn(d.DIABETE4,(1,),(2,3,4)),'cardiovascular':cv,'current_asthma':asthma,'COPD':yn(d.CHCCOPD3),'kidney':yn(d.CHCKDNY2),'arthritis':yn(d.HAVARTH4)},index=d.index)
d['chronic']=np.where((conds==1).any(axis=1),1.,np.where(conds.notna().all(axis=1),0.,np.nan))
d['low_income']=np.where(d.income.notna(),(d.income<=5).astype(float),np.nan)
d['poor_health']=yn(d.GENHLTH,(4,5),(1,2,3))
CAT=['sex','age','race','income','education','employment','state']
core=['uninsured','cost_barrier','chronic',*CAT]
main=d.dropna(subset=core).copy();FLOW.append({'step':'Complete-case primary analysis','N':len(main)})
main.to_csv(O/'analysis_sample.csv.gz',index=False,compression='gzip')
MODELS={};PREV=[];MARG=[]
crit=student_t.ppf(.975,DF)
def prevalence(frame,label,outcome='cost_barrier'):
 a=frame.dropna(subset=[outcome]);w=a._LLCPWT.to_numpy();v=a[outcome].to_numpy();mu=np.average(v,weights=w)
 infl=w*(v-mu)/w.sum();se=float(np.sqrt(survey_cov(infl,a._H.to_numpy())[0,0]))
 item={'group':label,'outcome':outcome,'N':len(a),'weighted_prevalence':float(mu),'SE':se,'CI_lower':max(0,float(mu-crit*se)),'CI_upper':min(1,float(mu+crit*se))};PREV.append(item);return item
for ins in [0,1]:
 prevalence(main[main.uninsured==ins],['Insured','Uninsured'][ins])
 for flag in [0,1]:
  prevalence(main[(main.uninsured==ins)&(main.low_income==flag)],f"{'Uninsured' if ins else 'Insured'} / {'Income < $35k' if flag else 'Income >= $35k'}")
  prevalence(main[(main.uninsured==ins)&(main.chronic==flag)],f"{'Uninsured' if ins else 'Insured'} / {'Chronic condition' if flag else 'No listed chronic condition'}")

def fit(name,frame,outcome='cost_barrier',interaction=False,income_unknown=False,lpm=False,health=False):
 a=frame.copy()
 if income_unknown:a['income']=a.income.fillna(99)
 req=['uninsured',outcome,'chronic',*CAT]+(['poor_health'] if health else [])
 a=a.dropna(subset=req)
 w=a._LLCPWT.to_numpy();w=w/w.mean();y=a[outcome].to_numpy()
 X=pd.get_dummies(a[CAT].astype(int).astype(str),drop_first=True,dtype=float)
 X.insert(0,'chronic',a.chronic.to_numpy());X.insert(0,'uninsured',a.uninsured.to_numpy());X.insert(0,'Intercept',1.)
 if interaction:
  X['uninsured_x_low_income']=(a.uninsured*a.low_income).to_numpy();X['uninsured_x_chronic']=(a.uninsured*a.chronic).to_numpy()
 if health:X['poor_health']=a.poor_health.to_numpy()
 z=X.to_numpy();beta=np.zeros(z.shape[1]);beta[0]=logit(np.average(y,weights=w))
 if lpm:
  A=z.T@(w[:,None]*z);iv=np.linalg.inv(A);beta=iv@z.T@(w*y);p=z@beta;iterations=1
 else:
  for iterations in range(1,41):
   p=expit(z@beta);A=z.T@((w*p*(1-p))[:,None]*z);g=z.T@(w*(y-p));step=np.linalg.solve(A,g)
   old=np.sum(w*(y*(z@beta)-np.logaddexp(0,z@beta)));rate=1.
   while rate>1e-5:
    bnew=beta+rate*step;eta=z@bnew;new=np.sum(w*(y*eta-np.logaddexp(0,eta)))
    if new>=old-1e-8:break
    rate*=.5
   beta=bnew
   if abs(rate*step).max()<1e-8:break
  else:raise RuntimeError(name+' did not converge')
  p=expit(z@beta);A=z.T@((w*p*(1-p))[:,None]*z);iv=np.linalg.inv(A)
 score=z*(w*(y-p))[:,None]
 cov=iv@survey_cov(score,a._H.to_numpy())@iv;se=np.sqrt(np.diag(cov));pvals=2*student_t.sf(abs(beta/se),DF)
 tab=pd.DataFrame({'term':X.columns,'coefficient':beta,'survey_SE':se,'p_value':pvals,'CI_lower':beta-crit*se,'CI_upper':beta+crit*se})
 if not lpm:
  tab['odds_ratio']=np.exp(beta);tab['OR_CI_lower']=np.exp(tab.CI_lower);tab['OR_CI_upper']=np.exp(tab.CI_upper)
 tab.to_csv(O/f'{name}_coefficients.csv',index=False)
 MODELS[name]={'N':len(a),'iterations':iterations,'outcome':outcome,'model':'survey weighted LPM' if lpm else 'survey weighted logistic','terms':tab.to_dict('records')}
 group_influences={}
 # Standardize predictions over each group's observed covariate distribution.
 # Taylor influence includes coefficient uncertainty and reference-population
 # variability, retaining their covariance through the same PSU design.
 for group,mask in [('All',np.ones(len(a),dtype=bool)),('Income < $35k',(a.low_income==1).to_numpy()),('Income >= $35k',(a.low_income==0).to_numpy()),('Chronic condition',(a.chronic==1).to_numpy()),('No listed chronic condition',(a.chronic==0).to_numpy())]:
  if name not in ['primary','heterogeneity'] and group!='All':continue
  sel=np.flatnonzero(mask);z0=z[sel].copy();z1=z[sel].copy();j=list(X.columns).index('uninsured');z0[:,j]=0;z1[:,j]=1
  if interaction:
   j=list(X.columns).index('uninsured_x_low_income');z0[:,j]=0;z1[:,j]=a.low_income.to_numpy()[sel]
   j=list(X.columns).index('uninsured_x_chronic');z0[:,j]=0;z1[:,j]=a.chronic.to_numpy()[sel]
  pr0=z0@beta if lpm else expit(z0@beta);pr1=z1@beta if lpm else expit(z1@beta)
  wg=w[sel];sw=wg.sum();diff=pr1-pr0;ame=float(np.average(diff,weights=wg))
  if lpm:grad=np.sum((wg/sw)[:,None]*(z1-z0),axis=0)
  else:grad=np.sum((wg/sw)[:,None]*((pr1*(1-pr1))[:,None]*z1-(pr0*(1-pr0))[:,None]*z0),axis=0)
  influence=score@(iv@grad);influence[sel]+=wg*(diff-ame)/sw
  sdiff=float(np.sqrt(survey_cov(influence,a._H.to_numpy())[0,0]))
  group_influences[group]=(ame,influence)
  MARG.append({'model':name,'group':group,'N_reference':len(sel),'adjusted_insured_risk':float(np.average(pr0,weights=wg)),'adjusted_uninsured_risk':float(np.average(pr1,weights=wg)),'adjusted_difference':ame,'survey_SE':sdiff,'CI_lower':ame-crit*sdiff,'CI_upper':ame+crit*sdiff,'p_value':float(2*student_t.sf(abs(ame/sdiff),DF))})
 if name=='heterogeneity':
  rows=[]
  for group1,group0 in [('Income < $35k','Income >= $35k'),('Chronic condition','No listed chronic condition')]:
   e1,i1=group_influences[group1];e0,i0=group_influences[group0]
   delta=e1-e0;sd=float(np.sqrt(survey_cov(i1-i0,a._H.to_numpy())[0,0]))
   rows.append({'comparison':group1+' minus '+group0,'difference_in_adjusted_gaps':delta,'survey_SE':sd,'CI_lower':delta-crit*sd,'CI_upper':delta+crit*sd,'p_value':float(2*student_t.sf(abs(delta/sd),DF))})
  pd.DataFrame(rows).to_csv(O/'heterogeneity_gap_contrasts.csv',index=False)
 print(name,'N',len(a),'iterations',iterations,'uninsured_beta',round(beta[1],4),flush=True)
fit('primary',main)
fit('heterogeneity',main,interaction=True)
fit('working_age_18_64',main[main.age<=9])
fit('income_nonresponse_category',d,income_unknown=True)
fit('health_status_adjusted',main,health=True)
fit('linear_probability',main,lpm=True)
fit('no_regular_provider',main,outcome='no_provider')
pd.DataFrame(PREV).to_csv(O/'weighted_prevalences.csv',index=False)
pd.DataFrame(MARG).to_csv(O/'adjusted_risk_differences.csv',index=False)
pd.DataFrame(FLOW).to_csv(O/'sample_flow.csv',index=False)
summary={'title':'Insurance Coverage, Cost-Related Barriers, and Access to Care Among U.S. Adults','year':2024,'coverage':'49 states and Washington DC; Tennessee unavailable; territories excluded','N_raw':len(raw),'N_geographic':len(d),'N_primary':len(main),'number_states_plus_DC':int(d._STATE.nunique()),'number_strata':H,'number_PSU':len(d),'design_df':DF,'minimum_full_stratum_PSU':int(NH.min()),'singleton_strata':LONELY,'singleton_handling':'average estimable stratum variance imputation','low_income_definition':'Annual household income below $35,000; not poverty-adjusted','chronic_definition':'At least one of diabetes (excluding gestational/borderline), cardiovascular disease (MI/CHD/stroke), current asthma, COPD, kidney disease, arthritis','models':MODELS,'prevalences':PREV,'adjusted_differences':MARG}
(O/'summary.json').write_text(json.dumps(summary,indent=2))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(1,2,figsize=(11,4.6))
prev=pd.DataFrame(PREV).iloc[:0]
labels=['All adults','Income < $35k','Income >= $35k','Chronic condition','No listed condition']
for idx,ins in enumerate([0,1]):
 vals=[];errs=[]
 for label in labels:
  if label=='All adults':g='Uninsured' if ins else 'Insured'
  else:g=('Uninsured' if ins else 'Insured')+' / '+({'No listed condition':'No listed chronic condition'}.get(label,label))
  r=next(v for v in PREV if v['group']==g);vals.append(r['weighted_prevalence']*100);errs.append(r['SE']*crit*100)
 ax[0].bar(np.arange(5)+(idx-.5)*.34,vals,width=.34,yerr=errs,color=['#236c82','#c58c38'][idx],label=['Insured','Uninsured'][idx],capsize=2)
ax[0].set_xticks(range(5),['All','Lower\nincome','Higher\nincome','Chronic\ncondition','No listed\ncondition']);ax[0].set(ylabel='Could not see a doctor due to cost (%)',title='Survey-weighted observed prevalence');ax[0].legend(frameon=False)
names=['primary','working_age_18_64','income_nonresponse_category','health_status_adjusted','linear_probability']
for i,n in enumerate(names):
 r=next(x for x in MARG if x['model']==n and x['group']=='All');ax[1].errorbar(r['adjusted_difference']*100,i,xerr=r['survey_SE']*crit*100,fmt='o',color='#236c82',capsize=3)
ax[1].set_yticks(range(5),['Primary logit','Age 18–64','Income missing category','Health status adjusted','Linear probability']);ax[1].invert_yaxis();ax[1].axvline(0,color='gray',lw=.8);ax[1].set(xlabel='Uninsured minus insured difference (pp)',title='Adjusted differences and 95% survey CIs')
fig.tight_layout(rect=[0,.10,1,1]);fig.text(.5,.035,'2024 BRFSS, 49 states + DC. Primary N = 340,728. Lower income: household income < $35,000.\nObserved and adjusted estimates are associations; sensitivity samples differ.',ha='center',fontsize=9);fig.savefig(O/'results_overview.png',dpi=220);plt.close(fig)
print('COMPLETE',len(main),flush=True)
