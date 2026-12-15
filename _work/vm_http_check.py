# -*- coding: utf-8 -*-
"""VM 侧 HTTP 验收：token、/search 是否走向量、端到端延迟。"""
import json, sys, time, urllib.parse, urllib.request

API = 'http://127.0.0.1:8137'


def get(path, params=None, token='vmdev'):
    url = API + path
    if params:
        url += '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url)
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'ignore')[:120]
    except Exception as e:
        return 0, str(e)


print('--- health ---')
print(' ', get('/health', token=None))

for tok in ('vmdev', 'localdev'):
    code, _ = get('/stats', token=tok)
    print(f'--- /stats token={tok} -> {code}')

print('\n--- /search ---')
qs = ['Boss房间 伴偶 不能召唤 禁用', '杖1特攻打特效还是物理', '盾3特攻的伤害', '双重祝福']
for q in qs:
    t = time.time()
    code, d = get('/search', {'q': q, 'limit': 3})
    dt = (time.time() - t) * 1000
    if code != 200:
        print(f'  [{code}] {q} -> {d}')
        continue
    print(f'  [{dt:5.0f} ms] {q}  hit={d.get("hit")}')
    for x in (d.get('text') or [])[:3]:
        print(f'      {x["game"]} {x["id"]}  {x["text"][:48]}')

print('\n--- /answer ---')
t = time.time()
code, d = get('/answer', {'q': '银颅特殊怎么用', 'limit': 4})
print(f'  [{ (time.time()-t)*1000:.0f} ms] code={code} hit={d.get("hit") if isinstance(d, dict) else "?"}')
if isinstance(d, dict) and d.get('reply'):
    print(d['reply'][:400])
