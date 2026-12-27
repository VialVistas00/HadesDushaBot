from vision_index import *
g=images();init=json.loads((ROOT/'initial.json').read_text())
orig={k for k,(ori,_,w,h,f) in init.items() if ori and hashlib.md5(Path(f).read_bytes()).hexdigest()==k}
ret={f.stem for f in (ROOT/'retrieved').glob('*.img') if hashlib.md5(f.read_bytes()).hexdigest()==f.stem}
def status(k):
 if k in orig:return 'cache_verified'
 if k in ret:return 'recovered'
 if k not in init:return 'missing'
 return 'cache_other' if init[k][0] else 'thumb_only'
print(len(ret),len(orig),len(orig&ret))
a=collections.Counter(status(k) for k in g)
b=collections.Counter(status(k) for k in g for _ in g[k])
print(a,b)
print('downloaded bytes',sum(f.stat().st_size for f in (ROOT/'retrieved').glob('*')))
(ROOT/'audit.json').write_text(json.dumps(dict(unique=a,segments=b)))
