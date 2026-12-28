"""New videos use the same evidence pipeline, with a separate hold area for unsupported proposals."""
from worker import read,save,D,B,UID,busy
from pathlib import Path
from coach39 import build,sha,O
from mine39 import mine
from media import api
import extract38,re,subprocess,sys,shutil,time
def ingest(bv,j,ask):
 if not re.fullmatch('BV[A-Za-z0-9]{10}',bv):return
 s=read(O/'sources.json')
 if bv not in s:
  d=api('web-interface/view?bvid='+bv)
  if d['bvid']!=bv or d['owner']['mid']!=UID or d.get('is_upower_exclusive') or re.search('转载|搬运|代发',d['title']):return
  notes=list(extract38.pieces(bv,j))
  if len(notes)!=j['chunks'] or len(d['pages'])!=j['pages']:return
  for i,p in enumerate(d['pages']):
   if read(D/'full'/bv/str(i)/'coverage.json')['cid']!=p['cid']:return
  desc=re.sub(r'https?://\S+|\d{6,}|[^\n。！？]*(?:群号|加群|群内下载|微信|私信)[^\n。！？]*','',d['desc'].split('※Modded')[0][:2600])
  s[bv]=dict(bv=bv,mid=UID,title=d['title'],date=d['pubdate'],desc=desc,segments=len(notes))
  save(O/(bv+'.notes'),notes);save(O/'sources.json',s)
 if not (O/(bv+'.six')).exists():mine(s[bv],ask)
 if not (O/(bv+'.proposal')).exists():
  from ground39 import propose
  suggestion=propose(s[bv],read(O/(bv+'.six')),ask)
  save(O/(bv+'.proposal'),dict(needsReview=True,proposal=suggestion))
def publish():
 base,metrics=extract38.build()
 cards,short=build(base)
 before=read('verified35.json')
 assert before.keys()<=cards.keys()
 assert all(c['version']==38 and c.get('verified') and c.get('refs') for c in cards.values())
 assert not extract38.validate(cards)
 result=subprocess.run([shutil.which('node') or r'C:\Program Files\nodejs\node.exe','qa39.mjs'],capture_output=True,timeout=45)
 if result.returncode:raise ValueError('answer gate')
 stats=read(O/'summary.json')
 if stats['missing']:raise ValueError('missing evidence')
 save('verified35.json',cards);save('approved.json',short)
 save(O/'published.json',stats);save(D/'v38/published.json',metrics)
def review(ask,limit=2):
 completed=read('progress.json')['jobs']
 processed=read(O/'published.json')['review']
 due=[(b,j) for b,j in completed.items() if j.get('full') and b not in processed and j['state'] in ('accepted','verified','review')]
 if not due or busy():return 0
 try:
  for b,j in due:
   if busy():return 0
   ingest(b,j,ask)
  publish()
  return len(due)
 except Exception as e:
  save(O/'retry.json',dict(at=time.time(),reason=type(e).__name__))
  return 0
if __name__=='__main__':publish()
