"""Resource policy for the background learner only."""
import subprocess,time,psutil,json,threading
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'tuning36.json').read_text('utf-8-sig'))
def gpu():
 try:
  return list(map(int,subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,utilization.gpu','--format=csv,noheader,nounits'],timeout=4,creationflags=subprocess.CREATE_NO_WINDOW).decode().strip().split(',')))
 except Exception:return [0,100]
def reserve():
 return psutil.virtual_memory().available<10*1024**3 or psutil.cpu_percent(interval=.2)>75
cooldown=0
def choose():
 cpu=CFG['cpu']
 if time.monotonic()>cooldown and CFG['accelerate'] and not (ROOT/'cpu-only').exists():
  a,b=gpu()
  if a>=CFG['minStart'] and b<=10 and not reserve():
   return CFG['mode'],CFG['threads']
 return 'cpu',cpu
def params(mode):
 return {'base':['-ngl','0','--no-mmproj-offload'],'cpu':['-dev','none','-ngl','0','--no-mmproj-offload'],'mixed':['-dev','none','-ngl','0','--mmproj-device','Vulkan0']}[mode]
def pending():
 try:return json.loads((ROOT.parent/'brain-v2'/'vision-status.json').read_text('utf8')).get('pending',0)>0
 except Exception:return True
def watch(proc,mode,n,stop):
 def check():
  global cooldown
  try:
   task=psutil.Process(proc.pid)
   high=0
   while proc.poll() is None and not stop.wait(2):
    active=pending()
    load=psutil.cpu_percent(interval=.15)
    limit=4 if active or load>65 else n
    task.cpu_affinity(list(range(psutil.cpu_count()-limit,psutil.cpu_count())))
    if mode=='cpu':continue
    free,util=gpu()
    high=high+1 if util>=80 else 0
    if active or free<CFG['minKeep'] or high>=3:
     cooldown=time.monotonic()+600;stop.set();proc.terminate()
     return
  except (psutil.Error,OSError):return
 threading.Thread(target=check,daemon=True).start()
def record(data):
 p=ROOT/'performance36.json'
 try:rows=json.loads(p.read_text('utf8'))[-99:]
 except Exception:rows=[]
 rows.append(dict(at=int(time.time()),**data))
 tmp=p.with_suffix('.tmp')
 tmp.write_text(json.dumps(rows),'utf8');tmp.replace(p)
