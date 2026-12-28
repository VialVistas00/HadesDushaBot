"""Single-slot speculative Bilibili decoder. Never writes the learning ledger."""
import os,sys,time,json,shutil,tempfile,msvcrt,threading,re
from pathlib import Path
import psutil
D=Path(__file__).resolve().parent
os.chdir(D)
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def history(stage,**fields):
 fields.update(stage=stage,at=time.time(),pid=os.getpid())
 tmp=D/'prefetch37.tmp'
 tmp.write_text(json.dumps(fields),'utf8')
 tmp.replace(D/'prefetch37.json')
 with open('pipeline37.jsonl','a',encoding='utf8') as f:f.write(json.dumps(fields)+'\n')
def prepare(bv,current):
 if not all(re.fullmatch('BV[A-Za-z0-9]{10}',b) for b in [bv,current]) or bv==current:raise ValueError()
 with open('prefetch37.lock','a+b') as lock:
  lock.seek(0)
  try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:return
  dest=D/'full'/bv/'0'
  if dest.exists():return
  ledger=read('progress.json')['jobs']
  if ledger[bv]['state'] not in ('queued','retry') or ledger[current]['state']!='working':return
  if not (D/'full'/current/'0'/'coverage.json').exists():return
  proc=psutil.Process()
  proc.nice(psutil.IDLE_PRIORITY_CLASS)
  proc.cpu_affinity(proc.cpu_affinity()[:4])
  proc.ionice(psutil.IOPRIO_VERYLOW)
  start=time.time();mutex=threading.Lock()
  last=0;nextbyte=0;pause=False
  def gate(size=0):
   nonlocal last,nextbyte,pause
   with mutex:
    while True:
     now=time.monotonic()
     if now-last<.65:break
     last=now
     if dest.exists() or Path('stop37').exists() or time.time()-start>1200:raise InterruptedError('cancelled')
     if shutil.disk_usage(D).free<12*1024**3:raise InterruptedError('disk')
     busy=(Path('pause').exists() or psutil.virtual_memory().available<12*1024**3 or psutil.cpu_percent()>=70 or read('../brain-v2/vision-status.json').get('pending',0))
     if not busy:
      if pause:history('resumed',bv=bv,current=current)
      pause=False;break
     if not pause:history('yield',bv=bv,current=current)
     pause=True;time.sleep(1)
    if size:
     delay=nextbyte-time.monotonic()
     if delay>0:time.sleep(delay)
     nextbyte=time.monotonic()+size/(5*1024*1024)
  try:
   history('preparing',bv=bv,current=current)
   gate()
   import decoding37 as decoder
   decoder.gate=gate
   with tempfile.TemporaryDirectory(dir=D,prefix='stage37-') as scratch:
    root=Path(scratch)
    r=decoder.scan(bv,0,root,decoder.recognizer())
    gate()
    r.update(segments=len(r['speech']),prefetched=True,preparedAt=time.time(),producer=bv)
    folder=root/'0'
    if len(r['times'])!=6*r['groups'] or not all((folder/(str(i)+'.png')).stat().st_size for i in range(r['groups'])):raise ValueError()
    (folder/'coverage.json').write_text(json.dumps(r),'utf8')
    dest.parent.mkdir(exist_ok=True)
    if dest.exists():raise InterruptedError('taken')
    folder.rename(dest)
    history('ready',bv=bv,current=current,seconds=round(time.time()-start,2),groups=r['groups'],frames=r['decoded'])
  except Exception as e:history('fallback',bv=bv,current=current,reason=type(e).__name__)
if __name__=='__main__':prepare(*sys.argv[1:3])
