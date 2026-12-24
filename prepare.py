from pathlib import Path
import pandas as pd,numpy as np,zipfile,urllib.request,re,json
P=Path(__file__).resolve().parent;R=P/'raw';R.mkdir(parents=True,exist_ok=True);O=P/'results';O.mkdir(parents=True,exist_ok=True)
t=pd.read_html(R/'layout.html')[0];layout={str(r['Variable Name']):(int(r['Starting Column'])-1,int(r['Field Length'])) for _,r in t.iterrows()}
cols=['_STATE','_PSU','_STSTR','_LLCPWT','PRIMINS2','_HLTHPL2','MEDCOST1','PERSDOC3','CHECKUP1','SEXVAR','_AGEG5YR','_RACEGR3','EDUCA','INCOME3','EMPLOY1','GENHLTH','CVDINFR4','CVDCRHD4','CVDSTRK3','ASTHMA3','ASTHNOW','CHCCOPD3','CHCKDNY2','HAVARTH4','DIABETE4']
url='https://www.cdc.gov/brfss/annual_data/2024/files/SASOUT24_LLCP.zip'
if not (R/'sas_import.zip').exists():
 with urllib.request.urlopen(url,timeout=60) as response:(R/'sas_import.zip').write_bytes(response.read())
with zipfile.ZipFile(R/'sas_import.zip') as z:
 txt=z.read(z.namelist()[0]).decode(errors='replace');(R/'sas_import.sas').write_text(txt)
 j=txt.find('_LLCPWT ');print(txt[max(j-100,0):j+100],flush=True)
# Read only required columns, streaming the large fixed-width file from ZIP.
chunks=[]
with zipfile.ZipFile(R/'LLCP2024ASC.zip') as z,z.open(z.namelist()[0]) as f:
 reader=pd.read_fwf(f,colspecs=[(layout[k][0],sum(layout[k])) for k in cols],names=cols,header=None,chunksize=40000,dtype=float)
 for chunk in reader:
  chunks.append(chunk);print('Parsed',sum(len(x) for x in chunks),flush=True)
d=pd.concat(chunks,ignore_index=True);assert len(d)==457670
# Verify key columns against published all-area codebook frequencies.
checks={'_HLTHPL2':{1:413720,2:25406,9:18544},'MEDCOST1':{1:43363,2:412634},'SEXVAR':{1:217487,2:240183}}
for c,values in checks.items():
 for v,n in values.items():assert int((d[c]==v).sum())==n,(c,v,int((d[c]==v).sum()),n)
# The official SAS import uses column input; weights have explicit decimals.
assert re.search(r'_LLCPWT\s+1749-1758',txt)
assert d._LLCPWT.min()>0
assert 0 < d._LLCPWT.median() < 100000
decimals=0
# Preserve all geographic/design records for domain variance estimation.
d.to_csv(R/'selected_variables.csv.gz',index=False,compression='gzip')
(R/'extraction.json').write_text(json.dumps({'columns':{k:{'zero_based_start':layout[k][0],'length':layout[k][1]} for k in cols},'weight_implied_decimals':decimals,'codebook_frequency_checks':checks,'raw_n':len(d)},indent=2))
print('EXTRACTION VERIFIED',d._LLCPWT.describe().to_dict(),flush=True)
