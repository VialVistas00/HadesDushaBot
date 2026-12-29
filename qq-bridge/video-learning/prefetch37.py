"""Single-slot speculative Bilibili decoder. Never writes the learning ledger."""
import os,sys,time,json,shutil,tempfile,msvcrt,threading,re
from pathlib import Path
import psutil
D=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def history(stage,**fields):
 fields.update(stage=stage,at=time.time(),pid=os.getpid())
 tmp=D/'prefetch37.tmp'
 tmp.write_text(json.dumps(fields),'utf8')
 tmp.replace(D/'prefetch37.json')
 try:
  with (D/'pipeline37.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(fields)+'\n')
 except OSError:pass
def wait_for_cancel(event,seconds):
 if event.wait(seconds):raise InterruptedError('cancelled')

def prepare(bv,current):
 if not all(re.fullmatch('BV[A-Za-z0-9]{10}',b) for b in [bv,current]) or bv==current:raise ValueError()
 with (D/'prefetch37.lock').open('a+b') as lock:
  lock.seek(0)
  try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:return
  dest=D/'full'/bv/'0'
  if dest.exists() or any((D/f).exists() for f in ('stop35','stop37','no-prefetch','pause')):return
  ledger=read(D/'progress.json')['jobs']
  if ledger.get(bv,{}).get('state') not in ('queued','retry') or ledger.get(current,{}).get('state')!='working':return
  if not (D/'full'/current/'0'/'coverage.json').exists():return
  proc=psutil.Process()
  proc.nice(psutil.IDLE_PRIORITY_CLASS)
  proc.cpu_affinity(proc.cpu_affinity()[:4])
  proc.ionice(psutil.IOPRIO_VERYLOW)
  start=time.monotonic();mutex=threading.Lock()
  last=float("-inf");nextbyte=0;pause=False
  cancelled=threading.Event()
  def check_stop():
   if (cancelled.is_set() or dest.exists() or any((D/f).exists() for f in ('stop35','stop37','no-prefetch'))
       or time.monotonic()-start>1200):
    cancelled.set()
    raise InterruptedError('cancelled')
  def gate(size=0,force=False):
   nonlocal last,nextbyte,pause
   while True:
    with mutex:
     check_stop()
     now=time.monotonic()
     if not pause and not force and now-last<.65:break
     last=now
     if shutil.disk_usage(D).free<12*1024**3:raise InterruptedError('disk')
     busy=((D/'pause').exists() or psutil.virtual_memory().available<12*1024**3 or psutil.cpu_percent()>=70 or read(D.parent/'brain-v2/vision-status.json').get('pending',0))
     if not busy:
      if pause:history('resumed',bv=bv,current=current)
      pause=False;break
     if not pause:history('yield',bv=bv,current=current)
     pause=True
    wait_for_cancel(cancelled,1)
   if size:
    with mutex:
     now=time.monotonic()
     slot=max(nextbyte,now)
     nextbyte=slot+size/(5*1024*1024)
    if slot>now:wait_for_cancel(cancelled,slot-now)
    check_stop()
  try:
   history('preparing',bv=bv,current=current)
   gate()
   import decoding37 as decoder
   from repair38 import valid_sheet,validate_prefetch
   decoder.gate=gate
   decoder.cancelled=cancelled
   with tempfile.TemporaryDirectory(dir=D,prefix='stage37-') as scratch:
    root=Path(scratch)
    r=decoder.scan(bv,0,root,decoder.recognizer())
    gate()
    if r.get('page')!=1 or not isinstance(r.get('groups'),int) or r['groups']<1 or not r.get('cid'):
     raise ValueError('incomplete coverage')
    r.update(segments=len(r['speech']),prefetched=True,preparedAt=time.time(),producer=bv)
    folder=root/'0'
    groups=validate_prefetch(r,bv,r['cid'],1)
    for i in range(groups):
     gate()
     if not valid_sheet(folder/f'{i}.png'):raise ValueError('bad image')
    (folder/'coverage.json').write_text(json.dumps(r),'utf8')
    dest.parent.mkdir(exist_ok=True)
    gate(force=True)
    folder.rename(dest)
    history('ready',bv=bv,current=current,seconds=round(time.monotonic()-start,2),groups=r['groups'],frames=r['decoded'])
  except Exception as e:history('fallback',bv=bv,current=current,reason=type(e).__name__)
if __name__=='__main__':prepare(*sys.argv[1:3])
