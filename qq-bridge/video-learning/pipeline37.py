"""One speculative producer per active video; foreground owns every lesson."""
from pathlib import Path
import os,sys,re,json,subprocess,time,psutil
D=Path(__file__).resolve().parent
planned=None
child=None
def plan(bv):
 global planned
 planned=bv
child_bv=None
def info():
 try:
  data=json.loads((D/'prefetch37.json').read_text('utf8'))
  return data if isinstance(data,dict) else {}
 except (OSError,ValueError):return {}

def valid_bv(value):
 return isinstance(value,str) and re.fullmatch('BV[a-zA-Z0-9]{10}',value) is not None

def active(data):
 if not isinstance(data,dict) or data.get('stage') not in ('preparing','yield','resumed'):return False
 pid=data.get('pid')
 bv,current=data.get('bv'),data.get('current')
 stamp=data.get('at')
 if type(pid) is not int or pid<=0 or not valid_bv(bv) or not valid_bv(current) or bv==current:return False
 if type(stamp) not in (int,float) or not 0<stamp<float('inf'):return False
 try:
  proc=psutil.Process(pid)
  # The child uses an absolute script path plus two positional BV arguments.
  # Neither a stale PID nor an identically named script in another tree is ours.
  if proc.create_time()>stamp+1:return False
  args=proc.cmdline()
  return (len(args)>=4 and Path(args[-3])==D/'prefetch37.py' and
          args[-2:]==[bv,current] and proc.is_running())
 except (psutil.Error,OSError,ValueError,OverflowError):return False

def disabled():
 return any((D/name).exists() for name in ('pause','stop35','stop37','no-prefetch'))

def launch(current):
 global child,planned,child_bv
 bv,planned=planned,None
 if not valid_bv(bv) or not valid_bv(current) or current==bv:return
 if disabled() or (D/'full'/bv/'0').exists():return
 if child is not None and child.poll() is None:return
 state=info()
 if active(state):return
 if state.get('stage')=='ready' and state.get('bv')!=current:
  old=state.get('bv','')
  if valid_bv(old):
   folder=D/'full'/old/'0'
   try:
    from repair38 import validate_prefetch,valid_sheet
    meta=json.loads((folder/'coverage.json').read_text('utf8'))
    groups=validate_prefetch(meta,old,meta['cid'],1)
    job=json.loads((D/'progress.json').read_text('utf8'))['jobs'].get(old)
    if (job and job.get('state') in ('queued','working','retry') and not job.get('full')
        and meta.get('prefetched') and any(not (folder/f'{i}.lesson').exists()
          and valid_sheet(folder/f'{i}.png') for i in range(groups))):return
   except (OSError,ValueError,KeyError,TypeError,AttributeError):pass
 try:
  child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(D/'prefetch37.py'),bv,current],
    cwd=D,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS,
    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  child_bv=bv
 except OSError:pass
def await_ready(bv,guard,timeout=270):
 start=time.monotonic()
 while not (D/'full'/bv/'0'/'coverage.json').exists():
  remaining=timeout-(time.monotonic()-start)
  if remaining<=0:break
  # Popen returns before the child acquires the lock or records its PID.
  # After a worker restart, require fresh evidence from the process table.
  if child_bv!=bv or child is None or child.poll() is not None:
   state=info()
   if state.get('bv')!=bv or not active(state):break
  guard()
  if (D/'stop35').exists() or (D/'pause').exists():raise InterruptedError('paused')
  if (D/'stop37').exists():break
  time.sleep(min(1,remaining))
 return round(time.monotonic()-start,2)
def log(event,**fields):
 try:
  with (D/'pipeline37.jsonl').open('a',encoding='utf8') as f:
   f.write(json.dumps(dict(stage=event,at=time.time(),**fields))+'\n')
 except OSError:pass
