"""Independent numerical and extraction checks; run after analyze.py."""
from pathlib import Path
import json,ast
import numpy as np
import pandas as pd
from scipy.special import expit
P=Path(__file__).resolve().parent
s=pd.read_csv(P/'results/analysis_sample.csv.gz')
cat=['sex','age','race','income','education','employment','state']
X=pd.get_dummies(s[cat].astype(int).astype(str),drop_first=True,dtype=float)
X.insert(0,'chronic',s.chronic.to_numpy());X.insert(0,'uninsured',s.uninsured.to_numpy());X.insert(0,'Intercept',1.)
c=pd.read_csv(P/'results/primary_coefficients.csv').set_index('term').loc[X.columns]
z=X.to_numpy();w=s._LLCPWT.to_numpy();w/=w.mean();y=s.cost_barrier.to_numpy();b=c.coefficient.to_numpy();p=expit(z@b)
g=z.T@(w*(y-p));resid=float(np.max(np.abs(g))/len(s));assert resid<1e-8
step=1e-5;j=1
ll=lambda beta:np.sum(w*(y*(z@beta)-np.logaddexp(0,z@beta)))
bp=b.copy();bm=b.copy();bp[j]+=step;bm[j]-=step
fd=(ll(bp)-ll(bm))/(2*step)
assert abs(fd-g[j])/len(s)<1e-7
m=pd.read_csv(P/'results/adjusted_risk_differences.csv');r=m[(m.model=='primary')&(m.group=='All')].iloc[0]
z0=z.copy();z1=z.copy();z0[:,1]=0;z1[:,1]=1
rd=float(np.average(expit(z1@b)-expit(z0@b),weights=w));assert abs(rd-r.adjusted_difference)<1e-10
# Check implemented stratum-domain covariance against literal PSU summation.
module=ast.parse((P/'analyze.py').read_text());fn=next(x for x in module.body if isinstance(x,ast.FunctionDef) and x.name=='survey_cov')
ns={'np':np,'NH':np.array([3,2,1]),'H':3};exec(compile(ast.Module(body=[fn],type_ignores=[]),'survey_cov_check','exec'),ns)
scores=np.array([[1.,2.],[3.,1.],[2.,-1.] ]);hc=np.array([0,0,1]);full=np.array([[1.,2.],[3.,1.],[0.,0.],[2.,-1.],[0.,0.],[0.,0.]])
manual=np.zeros((2,2));start=0
for n in [3,2]:
 a=full[start:start+n];v=a-a.mean(0);manual+=n/(n-1)*(v.T@v);start+=n
manual*=1.5
err=float(abs(ns['survey_cov'](scores,hc)-manual).max());assert err<1e-10
out={'N_checked':len(s),'maximum_normalized_logit_score':resid,'finite_difference_gradient_error':float(abs(fd-g[j])/len(s)),'independent_adjusted_probability_difference':rd,'Taylor_domain_covariance_toy_max_error':err,'checks_passed':True}
(P/'results/validation.json').write_text(json.dumps(out,indent=2));print(out)
