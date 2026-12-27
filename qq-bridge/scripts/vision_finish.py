from vision_analyze import *
vl=json.loads((ROOT/'vl.json').read_text('utf8'))
idx=collect()
lm=Vision()
try:
 for k,v in idx.items():
  if k in vl and v[-1]==vl[k]['file']:continue
  with Image.open(v[-1]) as im:
   label=screen(lm,im)
   r=dict(file=v[-1],label=label[:5])
   if label[:1] in ('A','B'):r['detail']=detail(lm,im)
   vl[k]=r
   if len(vl)%50==0:save(ROOT/'vl.json',vl);print(len(vl),flush=True)
 save(ROOT/'vl.json',vl)
finally:lm.close()
