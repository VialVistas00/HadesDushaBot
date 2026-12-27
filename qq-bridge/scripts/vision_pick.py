from vision_analyze import *
idx=collect()
g=images()
keys=sorted(g)
ini=sorted(json.loads((ROOT/'initial.json').read_text()))
mapping={k:(ini.index(k) if k in ini else 1000+i) for i,k in enumerate(keys)}
def screen_index():
 refs=[feat(Image.open(idx[ini[i]][-1])) for i in (25,61,75,82,48,226,280,287)]
 path=ROOT/'scores.json';cache=json.loads(path.read_text()) if path.exists() else {}
 for k,(ori,_,w,h,f) in idx.items():
  if k in cache and cache[k][0]==f:continue
  if w<350 or w/h<1.12:continue
  with Image.open(f) as im:
   x=feat(im)
   scores=[sim(x,y) for y in refs]
   # stable right stats column, title bands, boon grid
   zones=[(slice(0,38),slice(52,80)),(slice(0,6),slice(0,80)),(slice(5,40),slice(59,80))]
   z=[max(sim(x[zone],y[zone]) for y in (refs[:4] if i==0 else refs[4:])) for i,zone in enumerate(zones)]
   cache[k]=[f,max(scores[:4]),max(scores[4:]),*z]
 save(path,cache)
 return cache
if __name__=='__main__':
 cache=screen_index()
 vl=json.loads((ROOT/'vl.json').read_text('utf8'))
 lst=[]
 for k,(f,a,b,r,t,s) in cache.items():
  if r>.50 or t>.46 and s>.44 or b>.59 or a>.605 or k in vl and vl[k]['label'][:1] in ('A','B'):lst.append(mapping[k])
 print(len(idx),len(cache),len(vl),len(lst));print(sorted(lst))
 save(ROOT/'pick.json',sorted(lst))
