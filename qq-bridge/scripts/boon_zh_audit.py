"""Rebuild H1 features from the installed game and audit the previous model.

No network, screenshots in outputs, or modifications to the original pack.
Usage: python -B -X utf8 qq-bridge/scripts/boon_zh_audit.py
"""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
from boon_assets import CONTENT,RAW,atlas
from boon_train import OUT,read,paths,ids,hold,tags,cropped
from boon_zh_source import local_map, TRAITS,ANIM,ZH,LOOT,DROPS
from boon_compile import get,bi
from collections import Counter
from importlib import import_module
import json,hashlib,numpy as np,re
from PIL import Image
from pathlib import Path
D=OUT.parent
def output(name,data):
 p=D/('boon-zh-'+name+'.json')
 p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),'utf8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def calibrate(proto,pixels):
 # Identical H1 highlight fit used in boon_fit.py, now keyed to resolved
 # texture-index rows, not by the first, possibly obsolete, Lua entry.
 names={n:j for j,n in enumerate(proto['labels'])}
 xy=[]
 for i in ids:
  with Image.open(paths[i]) as im:
   if abs(im.width/im.height-1920/1080)>.012:continue
  arr=cropped(i)
  for name in sorted(tags(i)):
   j=names.get(name)
   if j is None:continue
   slot=proto['slots'][j]
   if slot not in (0,1,3,4):continue
   y=bi._features(arr,[bi._positions(1)[slot]],65,1,get_pixels=True)[0]
   x=pixels[j]
   if np.corrcoef(x.ravel(),y.ravel())[0,1]>=.25:xy.append((x,y))
 x,y=np.moveaxis(np.asarray(xy),1,0)
 a=np.clip(((x-x.mean(axis=0))*(y-y.mean(axis=0))).mean(axis=0)/(x.var(axis=0)+100),.1,1.2)
 b=y.mean(axis=0)-a*x.mean(axis=0)
 z=bi._embed(np.clip(np.stack(pixels)*a+b,0,255),bi._basis(1)[1])
 proto['pinned']=np.rint(z*300).clip(-127,127).astype(int).tolist()
 return len(xy)

def build():
 bank,td,act=local_map(CONTENT)
 model=read(D/'boon-icons.json')['1']
 tr,cn,anim=[(CONTENT/f).read_text('utf-8-sig').splitlines()for f in (TRAITS,ZH,ANIM)]
 for texture,records in bank.items():
  for t in records:
   assert t['trait']in tr[t['traitLine']-1] and t['icon']in tr[t['iconLine']-1]
   assert t['name']in cn[t['localizationLine']-1] and texture in anim[t['animationLine']-1]
 old_lookup={tuple(v):i for i,v in enumerate(model['vectors'])}
 assert len(old_lookup)==len(model['labels'])
 assert len({t for t,v in act.items() if 'WeaponUpgrade' in v})==82
 sprites=dict(atlas(CONTENT/'Win/Packages',bank))
 assert set(sprites)==set(bank),'Some UI assets unavailable'
 counts=Counter()
 review=[]
 meta={'labels':[],'blocked':[],'vectors':[],'slots':[],'headers':model['headers']}
 pixels=[]
 excluded={'GodModeTrait','UnusedWeaponBonusTrait','UnusedWeaponBonusTraitAddGems','DiscountTrait'}
 props=(CONTENT/TRAITS).read_text('utf-8-sig')
 npcs=(CONTENT/'Scripts/NPCData.lua').read_text('utf-8-sig')
 for i,(tex,im) in enumerate(sorted(sprites.items())):
  traits=bank[tex]
  for t in traits:
   tid=t['trait']
   if tid=='HadesShoutTrait' and 'TraitName = "HadesShoutTrait"' in props:t['sources'].append('HadesShoutKeepsake')
   if tid.startswith('BouldyBlessing_') and '"'+tid+'"' in npcs:t['sources'].append('BouldyBlessing')
  active=[t for t in traits if t['sources'] and t['trait']not in excluded]
  # Preserve the ordinary-cast placeholder for blocked cast variants.
  choice=min(active or traits,key=lambda t:t['trait'].startswith('ShieldLoadAmmo_'))
  slot={'Melee':0,'Secondary':1,'Ranged':2,'Rush':3,'Shout':4,None:-1}[choice['slot']]
  names={r['name'] for r in active}
  blocked=''
  if not active:blocked='not-boon' if choice['trait']in excluded else 'not-in-pool'
  elif slot==2:blocked='cast-variant'
  elif len(names)>1:blocked='ambiguous'
  if blocked:meta['blocked'].append(i);counts[blocked]+=1
  else:
   counts['enabled']+=1
   if 'WeaponUpgrade' in choice['sources']:counts['enabled_hammers']+=1
  if len({x['name'] for x in traits})>1:counts['multiple_names']+=1
  pix=bi._features(np.array(im),[(im.width/2,im.height/2)],130,1,get_pixels=True)[0]
  pixels.append(pix)
  vec=np.rint(bi._embed(pix[None],bi._basis(1)[1])[0]*300).clip(-127,127).astype(int).tolist()
  meta['vectors'].append(vec);meta['labels'].append(choice['name']);meta['slots'].append(slot)
  j=old_lookup.get(tuple(vec));old_label=None;old_blocked=None
  if j is None:counts['added_templates']+=1
  else:
   old_label=model['labels'][j];old_blocked=j in model['blocked']
   counts['old_features_verified']+=1
   if old_label in {t['name']for t in traits}:counts['old_labels_in_sources']+=1
   if old_label!=choice['name']:counts['updated_label']+=1
   if old_blocked and not blocked:counts['unblocked']+=1
   if not old_blocked and blocked:counts['newly_blocked']+=1
  review.append(dict(modelIndex=i,previousIndex=j,texture=tex,previous=old_label,previousBlocked=old_blocked,name=choice['name'],trait=choice['trait'],slot=slot,
                     blocked=blocked or None,candidates=traits))
 assert counts['old_features_verified']==len(model['labels'])
 assert counts['enabled_hammers']==82
 counts['templates']=len(review)
 counts['pin_training_examples']=calibrate(meta,pixels)
 for i,vec in enumerate(meta['vectors']):
  j=old_lookup.get(tuple(vec))
  if j is not None and model['pinned'][j]==meta['pinned'][i]:counts['old_pin_features_verified']+=1
 assert counts['old_pin_features_verified']==len(model['labels'])
 counts['old_blocked']=len(model['blocked']);counts['old_available']=len(model['labels'])-len(model['blocked'])
 counts['unique_zh_labels']=len(set(meta['labels']))
 counts['source_trait_ids']=len(set(t['trait'] for item in review for t in item['candidates']))
 counts['renamed_previously_enabled']=sum(x['previous']is not None and not x['previousBlocked'] and x['name']!=x['previous'] for x in review)
 counts['previous_backfill_unknown_names']=len({t for x in read(D/'boon-backfill.json')for t in x['boons']} - {x['name']for row in review for x in row['candidates']})
 audit={'summary':dict(counts),'files':{},'templates':review}
 for f in [ZH,TRAITS,LOOT,DROPS,ANIM,'Scripts/UIScripts.lua','Scripts/NPCData.lua','Scripts/RoomManager.lua','Scripts/RunManager.lua','Win/Packages/GUI.pkg_manifest','Win/Packages/GUI.pkg']:
  digest=sha(CONTENT/f)
  audit['files'][f]=dict(sha256=digest,local_snapshot_identical=sha(RAW/f)==digest if (RAW/f).exists() else None)
 return {'version':1,'1':meta},audit

def backfill(model):
 rows=read(D/'pact-image-index.LOCAL.json')
 freq=Counter((r['game'],r['time'],r['level']) for r in rows)
 c=Counter();out=[]
 for row in rows:
  c['rows']+=1
  if row['game']!=1:c['other_game']+=1;continue
  if not row['time']or row['level']is None:c['missing_key']+=1;continue
  if freq[1,row['time'],row['level']]!=1:c['shared_key']+=1;continue
  res=bi.recognize(get(row['path']),model)
  if res['game']!=1 or not res['boons']:c['rejected']+=1;continue
  fields={key:row[key]for key in ('game','time','level','weapon','aspect')}
  fields['boons']=res['boons']
  out.append(fields)
  c['accepted']+=1;c['labels']+=len(res['boons'])
 def indexed(records):return {(r['time'],r['level']):set(r['boons'])for r in records}
 old=indexed(read(D/'boon-backfill.json'));new=indexed(out)
 added,removed=Counter(),Counter()
 for key in old.keys()|new.keys():
  added.update(new.get(key,set())-old.get(key,set()))
  removed.update(old.get(key,set())-new.get(key,set()))
 c.update({'original_rows':len(old),'original_labels':sum(map(len,old.values())),'added_labels':sum(added.values()),'removed_labels':sum(removed.values())})
 return out,dict(**c,added=dict(added.most_common()),removed=dict(removed.most_common()))

def hammer_check(audit,rows):
 by_name={x['name']:x['trait']for x in audit['templates']if not x['blocked'] and any('WeaponUpgrade'in row['sources']for row in x['candidates'])}
 keys={'Bow':'弓','Spear':'矛','Sword':'剑','Gun':'炮','Shield':'盾','Fist':'拳'}
 checks=Counter(dict(checked=0,mismatch=0,unavailable=0))
 for r in rows:
  for n in r['boons']:
   if n not in by_name:continue
   if not r['weapon']:checks['unavailable']+=1;continue
   checks['checked']+=1
   if not any(by_name[n].startswith(k)and r['weapon'].startswith(w)for k,w in keys.items()):checks['mismatch']+=1
 return dict(checks)

if __name__=='__main__':
 from boon_validate import test
 model,audit=build()
 print(audit['summary'],flush=True)
 output('audit',audit)
 audit['validation']=test(model)
 print(audit['validation'],flush=True)
 out,audit['backfill']=backfill(model)
 audit['hammer_check']=hammer_check(audit,out)
 print(audit['backfill'],flush=True)
 output('audit',audit)
 output('icons',model)
 output('backfill',out)
 from boon_zh_report import render
 render(D,audit)
