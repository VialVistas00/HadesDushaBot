import json, os, subprocess, time
PY = r'C:\Users\HPCT\tools\python\python.exe'
env = dict(os.environ); env.update(HADES_KB_TOKEN='vmdev', HADES_KB_API='http://127.0.0.1:8137', PYTHONIOENCODING='utf-8')
p = subprocess.Popen([PY, r'D:\hades-kb\tools\hades_kb_mcp.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='gbk', errors='replace', bufsize=1, env=env)
def rpc(m):
    p.stdin.write(json.dumps(m) + '\n'); p.stdin.flush(); return json.loads(p.stdout.readline())
rpc({'jsonrpc':'2.0','id':1,'method':'initialize','params':{}})
qs = ['\u76fe3\u7279\u653b\u7684\u4f24\u5bb3', '\u5173\u7fbd\u5f62\u6001 \u600e\u4e48\u89e3\u9501', '\u53cc\u91cd\u795d\u798f']
t0 = time.time()
for i, q in enumerate(qs, 10):
    t = time.time()
    r = rpc({'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'hades_search','arguments':{'query':q,'limit':3}}})
    txt = r['result']['content'][0]['text']
    err = r['result'].get('isError')
    ids = [l.strip() for l in txt.splitlines() if 'Id:' in l]
    print(f'[{ (time.time()-t)*1000:5.0f}ms] isError={err}  {q}')
    for x in ids[:3]: print('      ', x)
print(f'total {time.time()-t0:.2f}s')
p.stdin.close(); p.terminate()
