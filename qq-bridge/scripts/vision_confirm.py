from vision_analyze import *
sys.stdout.reconfigure(encoding='utf8')
rows=[s.split('|') for s in (ROOT/'verified.txt').read_text('utf8').splitlines() if s]
keys=sorted(images())
ini=sorted(json.loads((ROOT/'initial.json').read_text()))
idx=collect()
ids=[int(i) for r in rows for i in r[0].split(',')]
vl=json.loads((ROOT/'vl.json').read_text('utf8'))
todo=[(i,ini[i] if i<1000 else keys[i-1000]) for i in ids]
print('cases',len(rows),'screens',len(ids),'pass2',sum(not vl.get(k,{}).get('detail') for i,k in todo),flush=True)
lm=Vision()
try:
 for i,k in todo:
  if vl.get(k,{}).get('detail'):continue
  with Image.open(idx[k][-1]) as im:
   vl.setdefault(k,dict(file=idx[k][-1],label='review'))['detail']=detail(lm,im)
  save(ROOT/'vl.json',vl)
 print('done',flush=True)
finally:lm.close()
