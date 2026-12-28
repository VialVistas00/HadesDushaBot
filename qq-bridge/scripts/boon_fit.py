from boon_model import *
def pin_fit(meta):
 labels=mapping();icons=dict(atlas(CONTENT/'Win/Packages',labels))
 pix={}
 for k,img in sorted(icons.items()):
  n=labels[k][0][1]
  if n not in meta['labels']:continue
  pix[n]=bi._features(np.array(img),[(75,75)],130,1,get_pixels=True)[0]
 slotpairs=[]
 for i in ids:
  if abs(Image.open(paths[i]).width/Image.open(paths[i]).height-1920/1080)>.012:continue
  arr=cropped(i)
  for n in sorted(tags(i)):
   if n not in meta['labels']:continue
   j=meta['labels'].index(n);pos=meta['slots'][j]
   if pos not in [0,1,3,4]:continue
   y=bi._features(arr,[bi._positions(1)[pos]],65,1,get_pixels=True)[0]
   x=pix[n]
   if np.corrcoef(x.reshape(-1),y.reshape(-1))[0,1]<.25:continue
   slotpairs.append([x,y])
 print('pin-fit examples',len(slotpairs))
 x,y=np.moveaxis(np.array(slotpairs),1,0)
 a=((x-x.mean(axis=0))*(y-y.mean(axis=0))).mean(axis=0)/(x.var(axis=0)+100)
 a=a.clip(.10,1.2)
 b=y.mean(axis=0)-a*x.mean(axis=0)
 z=np.stack([pix[n]for n in meta['labels']])
 v=bi._embed((a*z+b).clip(0,255),bi._basis(1)[1])
 meta['pinned']=np.rint(v*300).clip(-127,127).astype(int).tolist()
 return meta
