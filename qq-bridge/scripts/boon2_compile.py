"""Build independent Hades II signatures; does not load or write Hades I output."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
 os.environ[key]='1'
from boon_compile import *
TRAIN=(48,226,280,287,1500,1761,1902,2464,3380)
def calibrate(meta,sprites):
 # Fit the white highlight tint from independently transcribed pin labels.
 # Use just the known main-slot rows or a uniquely matched unordered column.
 pix={name:bi._features(np.array(sprites[name]),[(75,75)],130,2,partial=True,get_pixels=True)[0] for name in meta['labels']}
 pairs=[]
 for i,g,l,t,f,tags in history():
  if g!=2 or i not in TRAIN:continue
  im=get(f)
  h,w=im.shape[:2];scale=min(w/1920,h/1080)
  offsets=(0,h-1080*scale)
  centers=np.array(bi._positions(2))*scale+offsets
  observed=bi._features(im,centers,scale*65,2,partial=True,get_pixels=True)
  scores=bi._matrix(im,2,meta,(-round((w/scale-1920)/2,1),round((h/scale-1080)/2,1)),True)
  for name in sorted(tags):
   if name not in pix:continue
   k=meta['labels'].index(name)
   slot=meta['slots'][k]
   if slot<0:slot=int(np.argmax(scores[5:,k]))+5
   if scores[slot,k]<.57 or scores[slot,k]-np.delete(scores[slot],k).max()<.05:continue
   pairs.append((pix[name],observed[slot]))
 x,y=np.moveaxis(np.array(pairs),1,0)
 # Estimate an achromatic light/offset field, shared among all boons.
 # Spatially smooth via a single fit across channels and sample points.
 a=np.clip(np.cov(x.ravel(),y.ravel())[0,1]/x.var(),.5,1.4)
 b=(y-a*x).mean(axis=0,keepdims=True)
 b=.55*b+.45*b.mean(axis=1,keepdims=True)
 proto=np.clip(np.stack([pix[n]for n in meta['labels']])*a+b,0,255).astype('f')
 scores=bi._embed(proto,bi._basis(2,True)[1],True)
 meta['pinned']=np.rint(scores*300).clip(-127,127).astype(int).tolist()
 print('overlay examples',len(pairs),round(a,2))
def create2():
 model=build1(2)
 labels=mapping2()
 sprites=dict(atlas(CONTENT2/'Packages/1080p',labels))
 maps={v[0][1]:sprites[k] for k,v in labels.items() if k in sprites}
 feats=[]
 for name in model['labels']:
  vec=bi._features(np.array(maps[name]),[(75,75)],130,2,partial=True)[0]
  feats.append(np.rint(vec*300).clip(-127,127).astype(int).tolist())
 model['pinned']=feats
 calibrate(model,maps)
 refs={i:f for i,g,lv,t,f,z in history() if g==2}
 model['headers']=[np.rint(bi._header(get(refs[i]),2,[(0,0)])[0]*250).astype(int).tolist() for i in (48,287)]
 return {'version':1,'2':model}
if __name__=='__main__':
 m=create2()
 print('labels',len(m['2']['labels']),'blocked',len(m['2']['blocked']))
 (OUT.parent/'boon2-icons.json').write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')),'utf8')
