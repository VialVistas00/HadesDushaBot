"""New videos use the same evidence pipeline, with a separate hold area for unsupported proposals."""
from worker import read,save,D,B,UID,busy
from pathlib import Path
from coach39 import build,sha,O,RejectedCoachCards
from mine39 import mine
from media import api
import extract38,json,re,subprocess,sys,shutil,time,hashlib
def fingerprint(*parts):
 return hashlib.sha256(json.dumps(parts,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def ingest(bv,j,ask):
 if not re.fullmatch('BV[A-Za-z0-9]{10}',bv):return False
 s=read(O/'sources.json')
 cached=bv in s
 if not cached:
  d=api('web-interface/view?bvid='+bv)
  if d['bvid']!=bv or d['owner']['mid']!=UID or d.get('is_upower_exclusive') or re.search('转载|搬运|代发',d['title']):return False
  notes=list(extract38.pieces(bv,j))
  if len(notes)!=j['chunks'] or len(d['pages'])!=j['pages']:return False
  for i,p in enumerate(d['pages']):
   if read(D/'full'/bv/str(i)/'coverage.json')['cid']!=p['cid']:return False
  desc=re.sub(r'https?://\S+|\d{6,}|[^\n。！？]*(?:群号|加群|群内下载|微信|私信)[^\n。！？]*','',d['desc'].split('※Modded')[0][:2600])
  s[bv]=dict(bv=bv,mid=UID,title=d['title'],date=d['pubdate'],desc=desc,segments=len(notes))
  save(O/(bv+'.notes'),notes);save(O/'sources.json',s)
 if s[bv].get('mid')!=UID or s[bv].get('bv')!=bv:return False
 if bv not in {r['bv'] for r in read(B/'src/v32-lessons.json') if r['mid']==UID}:
  source=read(D/(bv+'.full-note'))
  if source.get('mid')!=UID or source.get('bv')!=bv:return False
 src=s[bv]
 if type(j['chunks']) is not int or j['chunks']<=0 or src.get('segments')!=j['chunks']:return False
 if not src.get('title') or not isinstance(src.get('desc'),str):return False
 if cached:notes=[list(row) for row in extract38.pieces(bv,j)]
 if len(notes)!=j['chunks']:return False
 six=O/(bv+'.six')
 proposal=O/(bv+'.proposal')
 item=read(six) if six.exists() else None
 if item is not None and (item.get('bv')!=bv or item.get('mid')!=UID or item.get('examined')!=j['chunks']):return False
 prior=read(proposal) if proposal.exists() else {}
 if prior.get('needsReview') is False:return False
 # Commit each stage independently. An interrupted proposal can reuse the
 # extracted fields only when both the evidence and output still match.
 key=fingerprint('six-v4',src,notes)
 payload={k:v for k,v in (item or {}).items() if k!='evidenceDigest'}
 if item is None or item.get('evidenceDigest')!=fingerprint(key,payload):
  if busy():raise InterruptedError()
  item=mine(src,ask,notes)
  item['evidenceDigest']=fingerprint(key,item)
  save(six,item)
 path=O/(bv+'.notes')
 if cached and (not path.exists() or read(path)!=notes):save(path,notes)
 if prior.get('evidenceDigest')!=fingerprint('proposal-v12',item,prior.get('proposal')):
  if busy():raise InterruptedError()
  from ground39 import propose
  suggestion=propose(src,item,ask)
  save(proposal,dict(needsReview=True,proposal=suggestion,evidenceDigest=fingerprint('proposal-v12',item,suggestion)))
 return True

def _outputs():
 return [D/'verified35.json',D/'approved.json',O/'published.json',D/'v38/published.json']

def recover():
 # The worker holds the single-writer lock. Never accept paths from the journal.
 pending=O/'publish.pending'
 if not pending.exists():return
 journal=read(pending)
 active=read(O/'answers.json')
 if active['generation']!=journal['generation']:
  if active['generation']!=journal['previous']:raise ValueError('unexpected publication generation')
  fingerprints=journal.get('original')
  if fingerprints:
   # A missing backup is valid only for a file already restored by an
   # interrupted recovery. Reject tampered or lost backups before any moves.
   for index,path in enumerate(_outputs()):
    if not journal['existed'][index]:continue
    old=O/f'rollback-{index}.bak'
    copy=old if old.exists() else path
    if not copy.exists() or hashlib.sha256(copy.read_bytes()).hexdigest()!=fingerprints[index]:
     raise ValueError('unverifiable publication backup')
  for index,path in enumerate(_outputs()):
   old=O/f'rollback-{index}.bak'
   if journal['existed'][index]:
    if old.exists():old.replace(path)
    elif not path.exists():raise ValueError('missing publication backup')
   elif path.exists():path.replace(O/f'rollback-{index}.unpublished')
 elif journal.get('resolveAlerts'):
  # The new answer snapshot is authoritative. Repeat safely after a crash.
  save(O/'mechanic-alerts.json',dict(cards={},questions=[],resolvedGeneration=active['generation']))
 pending.unlink(missing_ok=True)

def commit(cards,short,stats,metrics):
 import uuid
 live=O/'answers.json'
 targets=_outputs()
 if not live.exists():
  save(live,dict(generation='initial',cards=read(targets[0]),short=read(targets[1])))
 previous=read(live)['generation']
 token=uuid.uuid4().hex
 existed=[path.exists() for path in targets]
 # Stage all rollback material before modifying any live file. Restoration
 # uses same-volume renames, so even a disk-full error can be unwound.
 for index,path in enumerate(targets):
  if existed[index]:shutil.copyfile(path,O/f'rollback-{index}.bak')
 hashes=[hashlib.sha256(p.read_bytes()).hexdigest() if present else None for p,present in zip(targets,existed)]
 save(O/'publish.pending',dict(generation=token,previous=previous,existed=existed,original=hashes,resolveAlerts=(O/'mechanic-alerts.json').exists()))
 try:
  for path,data in zip(targets,[cards,short,stats,metrics]):save(path,data)
  save(live,dict(generation=token,cards=cards,short=short))
 except Exception:
  recover()
  raise
 recover()

def publish(eligible=None):
 recover()
 base,metrics=extract38.build(eligible=eligible)
 if eligible is not None and set(metrics['audit'])!=eligible:raise ValueError('source coverage changed')
 cards,short=build(base,eligible=eligible)
 before=read('verified35.json')
 alerts=O/'mechanic-alerts.json'
 blocked={}
 jobs=None
 for key in before.keys()-cards.keys():
  old=before[key]
  if old.get('kind')=='action':
   entry=metrics.get('actionReview',{}).get(key,{})
   audit=metrics['audit'].get(old.get('bv'),{})
   coverage=audit.get('actionCoverage')
   if jobs is None:jobs=read('progress.json')['jobs']
   job=jobs.get(old.get('bv'),{})
   if (old.get('version')!=38 or old.get('mid')!=UID or not coverage or
       entry.get('original')!=old or entry.get('needsReview') is not True or
       entry.get('reason')!='unsupported_sequence' or entry.get('coverage')!=coverage or
       coverage.get('weapon')!=old.get('weapon') or coverage.get('game')!=old.get('game') or
       job.get('full') is not True or job.get('pages')!=coverage.get('pages') or
       job.get('chunks')!=coverage.get('chunks') or coverage.get('chunks')!=audit.get('segments') or not 1<=old['page']<=coverage['pages']):
    raise ValueError('missing published action')
   continue
  entry=metrics.get('mechanicReview',{}).get(key,{})
  if (old.get('kind') not in ('mechanic','correction') or old.get('version')!=38 or entry.get('needsReview') is not True
      or entry.get('reason') not in ('changed_effect','missing_source') or entry.get('original')!=old):
   raise ValueError('missing published card')
  blocked[key]=dict(bv=old.get('bv'),kind=old['kind'],reason=entry['reason'],issues=entry.get('issues',{}))
 if blocked:
  previous=read(alerts) if alerts.exists() else {}
  if previous.get('cards')!=blocked:save(alerts,dict(cards=blocked,questions=[]))
 for card in cards.values():
  refs=card.get('refs')
  if card.get('version')!=38 or card.get('verified') is not True:
   raise ValueError('unverified card or incompatible version')
  if not isinstance(refs,list) or not refs or not all(isinstance(ref,str) and ref.strip() for ref in refs):
   raise ValueError('missing card references')
 if extract38.validate(cards)!=[]:raise ValueError('card validation failed')
 result=subprocess.run([shutil.which('node') or r'C:\Program Files\nodejs\node.exe','qa39.mjs'],capture_output=True,timeout=45)
 if result.returncode==42:
  keys=json.loads(result.stdout)
  if not isinstance(keys,list) or not keys:raise ValueError('invalid rejection report')
  videos={}
  for key in keys:
   card=cards.get(key)
   if key in before or not card or card.get('kind') not in ('coach-alternative','coach-summary') or not re.fullmatch('BV[A-Za-z0-9]{10}',card.get('bv','')):
    raise ValueError('unattributed rejection')
   videos.setdefault(card['bv'],set()).add(card['kind'])
  raise RejectedCoachCards(videos)
 if result.returncode:
  if blocked:
   for line in (getattr(result,'stderr',None) or b'').splitlines():
    if line.startswith(b'QA_MISSES '):
     questions=json.loads(line[len(b'QA_MISSES '):])
     save(alerts,dict(cards=blocked,questions=questions))
  raise ValueError('answer gate')
 stats=read(O/'summary.json')
 if eligible is not None and set(stats['review'])!=eligible:raise ValueError('review membership changed')
 if stats['missing']:raise ValueError('missing evidence')
 commit(cards,short,stats,metrics)
_review_index=None
def published_ids():
 global _review_index
 path=O/'published.json'
 try:stat=path.stat()
 except FileNotFoundError:
  _review_index=None
  return frozenset()
 stamp=(path,stat.st_ino,stat.st_mtime_ns,stat.st_size)
 if _review_index is None or _review_index[0]!=stamp:
  review=read(path)['review']
  if not isinstance(review,dict):raise ValueError('invalid review index')
  _review_index=(stamp,frozenset(review))
 return _review_index[1]

def _review_queue(jobs):
 processed=published_ids()
 path=O/'review-retries.json'
 delays=read(path) if path.exists() else {}
 now=time.time()
 due=[]
 counts=dict(due=0,reviewRetry=0,publishRetry=0)
 for b,j in jobs.items():
  if not j.get('full') or b in processed or not re.fullmatch('BV[A-Za-z0-9]{10}',b):continue
  if j['state'] not in ('accepted','verified','review'):continue
  delay=delays.get(b,{})
  if delay.get('after',0)<=now:due.append((b,j))
  elif str(delay.get('reason','')).startswith('publish:'):counts['publishRetry']+=1
  else:counts['reviewRetry']+=1
 # Give fresh jobs a chance before returning to a repeatedly broken record.
 due.sort(key=lambda pair:delays.get(pair[0],{}).get('tries',0))
 counts['due']=len(due)
 return due,processed,delays,counts

def review_counts(jobs):
 # Reporting is read-only, even during an interrupted publication.
 try:
  if (O/'publish.pending').exists():return None
  return _review_queue(jobs)[3]
 except (OSError,ValueError,TypeError,KeyError,AttributeError):return None

def _pending(jobs):
 recover()
 return _review_queue(jobs)[:3]

def waiting(jobs):
 return bool(_pending(jobs)[0])

def review(ask,limit=2):
 if limit<=0 or busy():return 0
 due,processed,delays=_pending(read('progress.json')['jobs'])
 if not due:return 0
 path=O/'review-retries.json'
 def defer(b,reason):
  attempts=delays.get(b,{}).get('tries',0)+1
  delays[b]=dict(reason=reason,tries=attempts,after=time.time()+min(21600,300*2**min(attempts-1,7)))
  save(path,delays)
 ready=set()
 for b,j in due[:limit]:
  if busy():return 0
  try:
   if ingest(b,j,ask):ready.add(b)
   else:defer(b,'not_eligible')
  except InterruptedError:return 0
  except Exception as e:defer(b,type(e).__name__)
 if not ready or busy():return 0
 try:
  while ready:
   try:
    publish(processed|ready)
    break
   except RejectedCoachCards as error:
    if not error.videos or not error.videos.keys()<=ready:raise
    if any(c.get('bv') in error.videos for c in read('verified35.json').values() if isinstance(c,dict)):raise
    reasons={'coach-summary':'RejectedSummaries','coach-alternative':'RejectedAlternatives','profile':'RejectedProfile'}
    for b,kinds in error.videos.items():
     reason=reasons[next(iter(kinds))] if len(kinds)==1 else 'RejectedCoachCards'
     defer(b,'publish:'+reason)
    ready.difference_update(error.videos)
    # Rebuild every output from the last committed snapshot, including
    # cross-video support and short answers. Never edit a rejected batch.
    if not ready or busy():return 0
 except InterruptedError:return 0
 except Exception as e:
  for b in ready:defer(b,'publish:'+type(e).__name__)
  return 0
 for b in processed|ready:delays.pop(b,None)
 save(path,delays)
 return len(ready)
def publish_cli():
 # A manual publication must not race the scheduled learner.
 import msvcrt
 with open(D/'worker.lock','a+b') as mutex:
  mutex.seek(0)
  try:msvcrt.locking(mutex.fileno(),msvcrt.LK_NBLCK,1)
  except OSError as err:raise RuntimeError('active learner holds worker.lock') from err
  publish()

if __name__=='__main__':publish_cli()
