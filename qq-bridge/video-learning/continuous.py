import worker as w
import pipeline37 as pipeline
from review39 import review
import os,time,msvcrt,contextlib
from pathlib import Path
def pulse(mode):
 w.save('heartbeat.json',dict(mode=mode,pid=os.getpid(),ts=time.time()))
def report(state):
 w.report(state)
 data=w.read('status.json')
 data.update(mode='continuous',cards=data.get('cards',0))
 w.save('status.json',data);w.save(w.today()+'.json',data)
def loop():
 last_scan=0
 while True:
  if Path('stop35').exists():return
  if w.busy():pulse('yield');time.sleep(10);continue
  s=w.read('progress.json');jobs=s['jobs']
  if s['day']['date']!=w.today():s['day']=dict(date=w.today(),new=0,processed=0)
  if s.get('scan')!=w.today() and time.time()-last_scan>900:
   last_scan=time.time()
   try:
    for a in w.discover():
     if a['bvid'] not in jobs:jobs[a['bvid']]={'state':'queued'};s['day']['new']+=1
    s.update(scan=w.today(),error='')
   except Exception as e:s['error']='catalogue:'+type(e).__name__
   report(s)
  targets=[(b,j) for b,j in jobs.items() if j['state'] in ('queued','working','retry') and (j.get('retryAfter',0)<=time.time() or (j.get('reason')=='JSONDecodeError' and j.get('tries')==1))]
  checked=w.read('v39/published.json')['review'] if Path('v39/published.json').exists() else {}
  waiting=any(j.get('full') and j['state'] in ('verified','accepted','review') and b not in checked for b,j in jobs.items())
  if not targets and not waiting:
   pulse('idle');time.sleep(60);continue
  with w.local() as ask:
   pulse('review');review(ask,2);report(s)
   if not targets:time.sleep(90);continue
   for index,(b,j) in enumerate(targets):
    pipeline.plan(targets[index+1][0] if index+1<len(targets) else None)
    if w.busy() or Path('stop35').exists() or s['day']['date']!=w.today():break
    if not w.re.fullmatch('BV[A-Za-z0-9]{10}',b):j['state']='excluded';continue
    pulse('learning');j['state']='working';s['last']=b;report(s)
    try:
     w.learn(b,j,ask,s,time.monotonic()+1800)
     s['day']['processed']+=1
    except InterruptedError:
     j['state']='queued';report(s);break
    except PermissionError:j['state']='excluded'
    except Exception as e:
     j['tries']=j.get('tries',0)+1;j['reason']=type(e).__name__
     j['state']='retry' if j['tries']<3 else 'failed';j['retryAfter']=time.time()+300*2**(j['tries']-1)
    report(s)
    if w.busy():break
    pulse('review');review(ask,2);report(s)
    if (w.dt.datetime.now().hour<7)!=night[0]:night[0]=not night[0];break
if __name__=='__main__':
 night=[w.dt.datetime.now().hour<7]
 with open('worker.lock','a+b') as f:
  f.seek(0)
  try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:raise SystemExit(0)
  while True:
   try:loop();break
   except Exception as e:pulse('retry:'+type(e).__name__);time.sleep(30)
