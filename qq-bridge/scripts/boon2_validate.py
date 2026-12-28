"""Evaluate H2 on held-out runs, then package only uniquely keyed rows."""
from boon2_compile import *
from collections import Counter
from time import perf_counter

def main():
 model=read(OUT.parent/'boon2-icons.json')
 assert set(model.keys())=={'version','2'}
 samples=read(OUT.parent/'pact-image-index.LOCAL.json')
 subset=[r for r in samples if r['game']==2]
 headings=Counter((r['time'],r['level'])for r in subset)
 dates=Counter(r['time']for r in subset)
 truth={p.resolve():(i,labels)for i,game,level,time,p,labels in history()if game==2}
 validation=Counter()
 total=Counter()
 runs=[]
 durations=[]
 for row in subset:
  path=Path(row['path'])
  i,targets=truth[path.resolve()]
  rgb=get(path)
  start=perf_counter()
  res=bi.recognize(rgb,model)
  durations.append((perf_counter()-start)*1000)
  pred=res['boons']
  total['images']+=1
  total['with_predictions']+=bool(pred)
  # 1923 is a second view of a training run; it is not a held-out sample.
  if i not in TRAIN and i!=1923:
   validation['screens']+=1
   validation['accepted']+=bool(pred)
   validation['all_predictions']+=len(pred)
   validation['reviewed_pin_labels']+=len(targets)
   validation['pins_in_model']+=len(targets.intersection(model['2']['labels']))
   validation['verified_overlap']+=len(targets.intersection(pred))
   if res['game']==2:
    for target in sorted(targets.intersection(model['2']['labels'])):
     k=model['2']['labels'].index(target)
     slot=model['2']['slots'][k]
     if slot<0:continue
     matches=[x for x in res['matches'] if x['slot']==slot]
     # Some old pins include two names for one slot, so do not assign
     # a negative to an unannotated or ambiguous row.
     if matches and sum(model['2']['slots'][model['2']['labels'].index(name)]==slot for name in targets.intersection(model['2']['labels']))==1:
      validation['known_slot']+=1;validation['known_slot_ok']+=int(matches[0]['name']==target)
  if not row['time']:total['missing_time']+=1;continue
  if headings[row['time'],row['level']]!=1 or row['level'] is None and dates[row['time']]!=1:total['shared_key']+=1;continue
  if res['game']!=2 or not pred:total['rejected']+=1;continue
  entry={k:row[k] for k in ('game','time','level','weapon','aspect')}
  entry['boons']=pred
  runs.append(entry)
  total['accepted']+=1;total['labels']+=len(pred);total['null_level']+=int(row['level'] is None)
 for i,g,l,t,p,z in history():
  if g!=1:continue
  validation['negative_images']+=1
  validation['false_accept']+=int(bool(bi.recognize(get(p),model)['boons']))
 for rgb in (np.zeros((1080,1920,3),np.uint8),np.full((1080,1920,3),255,np.uint8),np.random.default_rng(1).integers(0,256,(720,1280,3),dtype=np.uint8)):
  assert not bi.recognize(rgb,model)['boons']
 validation['median_ms']=round(float(np.median(durations)),2)
 validation['p95_ms']=round(float(np.percentile(durations,95)),2)
 print(dict(validation),dict(total),flush=True)
 assert validation['false_accept']==0 and len(runs)==len(set((r['time'],r['level'])for r in runs))
 if '--backfill' in sys.argv:
  for key,obj in [('backfill',runs),('metrics',dict(validation=dict(validation),backfill=dict(total),templates=len(model['2']['labels']),train_screens=len(TRAIN)))]:
   (OUT.parent/('boon2-'+key+'.json')).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),'utf8')
if __name__=='__main__':main()
