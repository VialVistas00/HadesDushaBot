"""Retrieve only original-size links carried by this group's OneBot events."""
from vision_index import ROOT,images,Image,Path,hashlib,json,collections
import requests,threading,concurrent.futures as cf,time,io,sys,urllib.parse
out=ROOT/'retrieved';out.mkdir(exist_ok=True)
idx=json.loads((ROOT/'index.json').read_text())
cache=ROOT/'fetch-results.json'
results=json.loads(cache.read_text()) if cache.exists() else {}
local=threading.local()
def get(pair):
 k,a=pair
 if not hasattr(local,'s'):
  local.s=requests.Session(); local.s.trust_env=False
 url=a[-1][1]['url']
 u=urllib.parse.urlsplit(url)
 if u.hostname not in ('multimedia.nt.qq.com.cn','gchat.qpic.cn') or u.username or u.port or not u.path.startswith(('/download','/gchatpic_new/')):return k,'invalid'
 url=u._replace(scheme='https').geturl()
 time.sleep(.3)
 try:
  with local.s.get(url,timeout=(5,18),stream=True,allow_redirects=False) as r:
   if r.status_code!=200:return k,str(r.status_code)
   b=bytearray()
   for chunk in r.iter_content(131072):
    b.extend(chunk)
    if len(b)>25000000:return k,'oversize'
  if len(b)<100:return k,'empty'
  with Image.open(io.BytesIO(b)) as img:
   if img.width*img.height>60000000:return k,'large'
   img.load()
  if hashlib.md5(b).hexdigest()!=k:return k,'unverified'
  (out/(k+'.img')).write_bytes(b)
  return k,'verified'
 except Exception as exc:return k,type(exc).__name__
def save():
 (ROOT/'fetch.tmp').write_text(json.dumps(results))
 (ROOT/'fetch.tmp').replace(cache)
 print(len(results),collections.Counter(results.values()),flush=True)
todo=[(k,a) for k,a in images().items() if (k not in idx or not idx[k][0] or hashlib.md5(Path(idx[k][-1]).read_bytes()).hexdigest()!=k) and k not in results]
todo.sort(key=lambda pair:pair[1][-1][0],reverse=True)
if '--probe' in sys.argv:todo=todo[:6]+[p for p in todo if 'gchat.qpic.cn/' in p[1][-1][1]['url']][:4]+todo[-4:]
with cf.ThreadPoolExecutor(4) as pool:
 for i in range(0,len(todo),40):
  batch=dict(pool.map(get,todo[i:i+40]))
  results.update(batch)
  save()
  if '429' in batch.values() or '403' in batch.values():break
