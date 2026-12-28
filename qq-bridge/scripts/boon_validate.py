"""Offline validation and anonymized backfill. Run from workspace root on CPU."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
from boon_train import *
sys.path.insert(0,str(ROOT/'src'))
import boon_icons as bi

def test(model):
 from time import perf_counter
 # Add back only the independently checked omissions in the five visible pins.
 # Do not count predictions on unannotated/unpinned slots as confirmed.
 extras={72:['大步流星'],82:['战患轮回','惊涛拍浪'],97:['海底激流'],107:['迪奥尼索司之援'],217:['走火入魔'],222:['拜倒裙下']}
 c=collections.Counter();times=[]
 valid=set(model['1']['labels'])-{model['1']['labels'][i] for i in model['1']['blocked']}
 for i in hold:
  with Image.open(paths[i])as im:arr=np.array(im.convert('RGB'))
  start=perf_counter();res=bi.recognize(arr,model);times.append((perf_counter()-start)*1000)
  labels=tags(i)|set(extras.get(i,[]))
  if i==82:labels.discard('战慧轮回')
  c['screens']+=1;c['accepted']+=int(bool(res['boons']))
  c['all_predicted']+=len(res['boons']);c['all_reviewed']+=len(labels)
  c['reviewed_supported']+=len(labels&valid);c['recovered']+=len(set(res['boons'])&labels)
  if not res['boons']:continue
  m=model['1'];pinned=bi._choose(bi._matrix(arr,1,m,partial=True),m,True)
  for idx,name,score in pinned:
   if not any(x['slot']==idx and x['name']==name for x in res['matches']):continue
   c['highlighted']+=1;c['highlight_verified']+=int(name in labels)
   if name not in labels:print('unmatched pin',i,name)
  for item in res['matches']:
   n=item['slot']
   if n>=5:continue
   gt={name for name in labels&valid if m['slots'][m['labels'].index(name)]==n}
   if gt:c['known_slot']+=1;c['known_slot_ok']+=int(item['name'] in gt)
 # Other game and non-result negative controls, restricted to reviewed game content.
 examples=[p for _,g,_,_,p,_ in history()if g==2]
 ini=sorted(read(V/'initial.json'));lookup=read(V/'vl.json')
 for i in (12,18,53,60,62,63,84,89,126,127,165,175,192,202,230,235,241,279,311,333,340):
  if ini[i]in lookup:examples.append(Path(lookup[ini[i]]['file']))
 for f in examples:
  if not f.is_file():continue
  with Image.open(f)as im:res=bi.recognize(np.array(im.convert('RGB')),model)
  c['negative_images']+=1;c['false_accept']+=int(bool(res['boons']))
 for arr in (np.zeros((1080,1920,3),np.uint8),np.full((720,1280,3),255,np.uint8),np.random.default_rng(1).integers(0,256,(720,1280,3),dtype=np.uint8)):
  assert not bi.recognize(arr,model)['boons']
 c['median_ms']=round(float(np.median(times)),2)
 c['p95_ms']=round(float(np.percentile(times,95)),2)
 return dict(c)

def backfill(model):
 idx=read(OUT.parent/'pact-image-index.LOCAL.json')
 freq=collections.Counter((r['game'],r['time'],r['level'])for r in idx)
 out=[];c=collections.Counter()
 for row in idx:
  c['rows']+=1
  if row['game']!=1:c['other_game']+=1;continue
  if not row['time']or row['level']is None:c['missing_key']+=1;continue
  if freq[1,row['time'],row['level']]!=1:c['shared_key']+=1;continue
  with Image.open(row['path'])as im:res=bi.recognize(np.array(im.convert('RGB')),model)
  if res['game']!=1 or not res['boons']:c['rejected']+=1;continue
  fields={key:row[key] for key in ('game','time','level','weapon','aspect')}
  fields['boons']=res['boons']
  out.append(fields)
  c['accepted']+=1;c['labels']+=len(res['boons'])
 (OUT.parent/'boon-backfill.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),'utf8')
 return dict(c)
if __name__=='__main__':
 model=read(OUT.parent/'boon-icons.json')
 model.pop('2',None)
 result={'validation':test(model)}
 print(result,flush=True)
 if '--backfill' in sys.argv:
  result['backfill']=backfill(model);print(result['backfill'])
  (OUT.parent/'boon-metrics.json').write_text(json.dumps(result,indent=2),'utf8')
