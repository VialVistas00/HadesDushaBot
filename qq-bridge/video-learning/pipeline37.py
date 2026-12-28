"""One speculative producer per active video; foreground owns every lesson."""
from pathlib import Path
import os,sys,re,json,subprocess,time,psutil
D=Path(__file__).resolve().parent
planned=None
child=None
def plan(bv):
 global planned
 planned=bv
def info():
 try:return json.loads((D/'prefetch37.json').read_text('utf8'))
 except Exception:return {}
def active(data):
 if data.get('stage') not in ('preparing','yield','resumed'):return False
 try:
  proc=psutil.Process(data['pid'])
  return proc.is_running() and 'prefetch37.py' in [Path(a).name for a in proc.cmdline()]
 except (KeyError,psutil.Error,ValueError):return False
def launch(current):
 global child,planned
 bv,planned=planned,None
 if not bv or not re.fullmatch('BV[a-zA-Z0-9]{10}',bv) or current==bv:return
 if (D/'no-prefetch').exists() or (D/'full'/bv/'0').exists():return
 if child is not None and child.poll() is None:return
 state=info()
 if active(state):return
 if state.get('stage')=='ready' and state.get('bv')!=current:
  old=state.get('bv','')
  if re.fullmatch('BV[a-zA-Z0-9]{10}',old) and any((D/'full'/old/'0').glob('*.png')):return
 try:
  child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(D/'prefetch37.py'),bv,current],
    cwd=D,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS,
    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 except OSError:pass
def await_ready(bv,guard,timeout=270):
 start=time.monotonic()
 while not (D/'full'/bv/'0'/'coverage.json').exists():
  state=info()
  if state.get('bv')!=bv or not active(state) or time.monotonic()-start>=timeout:break
  guard()
  time.sleep(1)
 return round(time.monotonic()-start,2)
def log(event,**fields):
 try:
  with (D/'pipeline37.jsonl').open('a',encoding='utf8') as f:
   f.write(json.dumps(dict(stage=event,at=time.time(),**fields))+'\n')
 except OSError:pass
