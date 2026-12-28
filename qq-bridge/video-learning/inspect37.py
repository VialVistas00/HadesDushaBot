"""Read-only pipeline progress; no image contents, prompts or credentials."""
import json,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent
def read(f):
 try:return json.loads((D/f).read_text('utf-8-sig'))
 except FileNotFoundError:return {}
def status():
 old=read('backup37/checkpoint.json')['jobs']
 s=read('progress.json');jobs=s['jobs']
 missing=[b for b,j in old.items() if b not in jobs or j.get('full') and not jobs[b].get('full') or j.get('chunks',0)>jobs[b].get('chunks',0)]
 live=jobs[s['last']]
 stages=[json.loads(x) for x in (D/'pipeline37.jsonl').read_text('utf8').splitlines() if x.strip()]
 prepared=read('prefetch37.json')
 cache=sum(1 for f in D.glob('stage37-*/0/*.png'))
 print(json.dumps(dict(now=time.strftime('%H:%M:%S'),completed=sum(bool(j.get('full')) for j in jobs.values()),total=len(jobs),lost=missing,working=s['last'],chunks=live.get('chunks'),state=live['state'],prefetch=prepared,pendingSheets=cache,handovers=[x for x in stages if x['stage']=='consumed'][-3:],error=s.get('error'))))
 return stages
until=time.monotonic()+(float(sys.argv[1]) if len(sys.argv)>1 else 0)
while time.monotonic()<until:
 if any(j.get('prefetched') and j.get('chunks') for j in read('progress.json')['jobs'].values()):break
 time.sleep(4)
status()
