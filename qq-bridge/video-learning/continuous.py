import worker as w
import pipeline37 as pipeline
from review39 import review,waiting as review_waiting,recover
import os,time,msvcrt,contextlib
from pathlib import Path
def pulse(mode):
 w.save('heartbeat.json',dict(mode=mode,pid=os.getpid(),ts=time.time()))
def report(state):
 w.report(state,mode='continuous')
def refresh(state):
 w.report(state,mode='continuous',refresh=True)
def loop():
 previous=getattr(w,'continuous_mode',False)
 w.continuous_mode=True
 try:return run_queue()
 finally:w.continuous_mode=previous

def run_queue():
 last_scan=0
 while True:
  if Path('stop35').exists():return
  recover()  # Restore compatibility files before yielding to QQ or scanning.
  if w.busy():pulse('yield');time.sleep(10);continue
  s=w.read('progress.json');jobs=s['jobs']
  today=w.today()
  dirty=s['day']['date']!=today
  if dirty:s['day']=dict(date=today,new=0,processed=0)
  if s.get('scan')!=today and time.time()-last_scan>900:
   last_scan=time.time()
   try:
    found=w.discover()
    day=w.roll_day(s)
    for a in found:
     if a['bvid'] not in jobs:jobs[a['bvid']]={'state':'queued'};day['new']+=1
    s.update(scan=day['date'],error='')
   except Exception as e:s['error']='catalogue:'+type(e).__name__
   dirty=True
  targets,changed=w.select_targets(jobs,continuous=True)
  if dirty or changed:report(s)
  else:refresh(s)
  waiting=review_waiting(jobs)
  if not targets and not waiting:
   pulse('idle');time.sleep(60);continue
  if w.busy() or Path('stop35').exists():continue
  with w.local() as ask:
   if w.busy() or Path('stop35').exists():continue
   pulse('review');review(ask,2);refresh(s)
   if not targets:continue
   for index,(b,j) in enumerate(targets):
    if w.busy() or Path('stop35').exists() or s['day']['date']!=w.today():break
    pipeline.plan(targets[index+1][0] if index+1<len(targets) else None)
    pulse('learning');j['state']='working';s['last']=b;report(s)
    try:
     w.learn(b,j,ask,s,time.monotonic()+1800,lambda:report(s))
     w.roll_day(s)['processed']+=1
    except InterruptedError:
     j['state']='queued';report(s);break
    except Exception as e:w.job_error(j,e,300)
    else:w.job_success(j)
    report(s)
    if w.busy() or Path('stop35').exists():break
    pulse('review');review(ask,2);refresh(s)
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
