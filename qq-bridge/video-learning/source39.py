from worker import D,read,save,UID,busy,B
from media import api
import time,re,shutil,sys,psutil,json
from pathlib import Path
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
O=D/'v39';O.mkdir(exist_ok=True)
backup=O/'before'
backup.mkdir(exist_ok=True)
for f in ['progress.json','status.json','linked35.json','verified35.json','approved.json','continuous.py','worker.py','extract38.py','studyfull.py','v38/published.json']:
 if not (backup/Path(f).name).exists():shutil.copy2(f,backup)
jobs=read('progress.json')['jobs']
sources=read(O/'sources.json') if (O/'sources.json').exists() else {}
for bv,j in jobs.items():
 if not j.get('full') or not re.fullmatch('BV[A-Za-z0-9]{10}',bv) or bv in sources:continue
 while busy():time.sleep(4)
 try:
  d=api('web-interface/view?bvid='+bv)
  if d['owner']['mid']!=UID or d['bvid']!=bv or d.get('is_upower_exclusive') or re.search('转载|搬运|代发',d['title']):continue
  notes=[]
  for i,p in enumerate(d['pages']):
   root=D/'full'/bv/str(i)
   c=read(root/'coverage.json')
   if p['cid']!=c['cid']:raise ValueError('cid')
   for k in range(c['groups']):
    a=read(root/(str(k)+'.lesson'))
    if a['times']!=c['times'][6*k:6*k+6]:raise ValueError('timeline')
    notes.append([i+1,int(a['times'][0]),a])
  desc=d['desc'].split('※Modded')[0][:2600]
  desc=re.sub(r'https?://\S+|\d{6,}|[^\n。！？]*(?:群号|加群|群内下载|微信|粉丝群)[^\n。！？]*','',desc)
  sources[bv]=dict(mid=UID,bv=bv,title=d['title'],desc=desc,date=d['pubdate'],segments=len(notes))
  save(O/(bv+'.notes'),notes);save(O/'sources.json',sources)
  print(len(sources),bv,len(notes),flush=True)
 except Exception as e:print(bv,type(e).__name__,flush=True)
 time.sleep(1.3)
