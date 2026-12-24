from pathlib import Path
import urllib.request,concurrent.futures,json,hashlib,time
P=Path(__file__).resolve().parent;R=P/'raw';R.mkdir(parents=True,exist_ok=True)
URLS={
'LLCP2024ASC.zip':'https://www.cdc.gov/brfss/annual_data/2024/files/LLCP2024ASC.zip',
'layout.html':'https://www.cdc.gov/brfss/annual_data/2024/llcp_varlayout_24_onecolumn.html',
'codebook.zip':'https://www.cdc.gov/brfss/annual_data/2024/zip/codebook24_llcp-v2-508.zip',
'weights.pdf':'https://www.cdc.gov/brfss/annual_data/2024/pdf/Complex-Sampling-Weights-and-Preparing-Module-Data-for-Analysis-2024-508.pdf',
'overview.pdf':'https://www.cdc.gov/brfss/annual_data/2024/pdf/Overview_2024-508.pdf',
'annual_data.html':'https://www.cdc.gov/brfss/annual_data/annual_2024.html'}
def get(item):
 name,url=item;p=R/name
 if not p.exists():
  for attempt in range(3):
   try:
    with urllib.request.urlopen(url,timeout=90) as r,p.open('wb') as f:
     while True:
      b=r.read(1024*1024)
      if not b:break
      f.write(b)
    break
   except Exception as e:
    p.unlink(missing_ok=True)
    if attempt==2:return {'file':name,'url':url,'error':str(e)}
    time.sleep(1)
 print(name,p.stat().st_size,flush=True)
 return {'file':name,'url':url,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:out=list(ex.map(get,URLS.items()))
(R/'sources.json').write_text(json.dumps(out,indent=2));print('DOWNLOAD COMPLETE',flush=True)
