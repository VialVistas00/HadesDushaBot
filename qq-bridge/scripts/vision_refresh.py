from vision_index import *
import requests,threading,time,concurrent.futures as cf,sys,io
base=Path(os.environ['NERONET_HOME']).resolve()/'config/local-token'
auth={'Authorization':'Bearer '+base.read_text().strip()}
ctx=threading.local()
def call(action,**p):
 if not hasattr(ctx,'client'):
  ctx.client=requests.Session();ctx.client.trust_env=False
 res=ctx.client.post('http://127.0.0.1:3000/'+action,json=p,headers=auth,allow_redirects=False,timeout=18).json()
 if res['retcode']!=0:raise RuntimeError(str(res['retcode']))
 return res['data']
def check():
 if str(call('get_login_info')['user_id'])!=os.environ['HADES_ACCOUNT']:raise RuntimeError('wrong account')
check()
g=images()
db=sqlite3.connect((base.parents[1]/'data/upper/messages.sqlite').as_uri()+'?mode=ro',uri=True)
mid=dict(db.execute("select sequence,message_id from messages where scene='group' and peer=? and sequence between ? and ?",(os.environ['HADES_GROUP'],int(os.environ['HADES_SEQ_FIRST']),int(os.environ['HADES_SEQ_LAST']))))
db.close()
out=ROOT/'retrieved';out.mkdir(exist_ok=True)
idx=json.loads((ROOT/'index.json').read_text())
status=ROOT/'refresh.json'
results=json.loads(status.read_text()) if status.exists() else {}
def fetch_one(k,seq,x):

 try:
  msg=call('get_msg',message_id=mid[seq])
  if str(msg.get('group_id'))!=os.environ['HADES_GROUP']:return k,'group-mismatch'
  url=next((p['data']['url'] for p in msg['message'] if p['type']=='image' and p['data']['file']==x['file']),None)
  if not url:return k,'not-found'
  u=urllib.parse.urlsplit(url)
  if u.hostname!='multimedia.nt.qq.com.cn' or u.scheme!='https' or u.port or u.username or not u.path.startswith('/download'):return k,'invalid'
  if url==x['url']:return k,'unchanged'
  with ctx.client.get(url,timeout=(6,18),stream=True,allow_redirects=False) as r:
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
 except RuntimeError as exc:return k,'api'+str(exc)
 except Exception as exc:return k,type(exc).__name__
def fetch(k):
 options=list({x['url']:(seq,x) for seq,x in g[k]}.values())[::-1]
 if '--alt' in sys.argv:options=options[1:]
 outcome='not-found'
 for seq,x in options:
  _,outcome=fetch_one(k,seq,x)
  if outcome not in ('404','unchanged','not-found'):break
 return k,outcome
if '--alt' in sys.argv:
 status=ROOT/'alt.json'
 results=json.loads(status.read_text()) if status.exists() else {}
todo=[k for k in g if k not in results and not (out/(k+'.img')).exists() and 'multimedia.nt.qq.com.cn/' in g[k][-1][1]['url'] and (k not in idx or not idx[k][0] or hashlib.md5(Path(idx[k][-1]).read_bytes()).hexdigest()!=k)]
if '--alt' in sys.argv:todo=[k for k in todo if len(set(x['url'] for _,x in g[k]))>1]
todo.sort(key=lambda k:(g[k][-1][1]['sub_type']!=0,-g[k][-1][0]))
if '--probe' in sys.argv:
 print(collections.Counter(fetch(k)[1] for k in todo[:4]+todo[-2:]))
else:
 with cf.ThreadPoolExecutor(5) as pool:
  for i in range(0,len(todo),30):
   check()
   batch=dict(pool.map(fetch,todo[i:i+30]))
   results.update(batch)
   status.write_text(json.dumps(results))
   print(len(results),collections.Counter(results.values()),flush=True)
   if any(x in batch.values() for x in ['429','403','group-mismatch']) or all(x.startswith('api') for x in batch.values()):break
   time.sleep(1)
