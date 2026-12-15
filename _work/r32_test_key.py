# -*- coding: utf-8 -*-
"""测试 Intern AI Token Plan 的 key 与模型可用性。"""
import io, sys, json, urllib.request, urllib.error, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KEY = 'sk-PLACEHOLDER'
BASE = 'https://discovery-api.intern-ai.org.cn/v1'


def call(path, payload=None, key=KEY, timeout=90):
    url = BASE + path
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(url, data=data, headers={
        'Authorization': 'Bearer ' + key,
        'Content-Type': 'application/json',
    })
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode('utf-8', 'replace')
            return r.status, body, round(time.time() - t0, 1)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:400], round(time.time() - t0, 1)
    except Exception as e:
        return None, f'{type(e).__name__}: {e}', round(time.time() - t0, 1)


print('=== /models ===')
st, body, dt = call('/models', timeout=30)
print('status', st, f'{dt}s')
if st == 200:
    try:
        d = json.loads(body)
        ids = [m.get('id') for m in d.get('data', [])]
        print('模型数', len(ids))
        for i in ids[:40]:
            print('  ', i)
    except Exception as e:
        print(body[:600])
else:
    print(body[:400])

print()
print('=== chat/completions (deepseek-v4.1-flash-1017) ===')
st, body, dt = call('/chat/completions', {
    'model': 'deepseek-v4.1-flash-1017',
    'messages': [{'role': 'user', 'content': '只回复两个字：在线'}],
    'max_tokens': 512,
    'stream': False,
})
print('status', st, f'{dt}s')
if st == 200:
    try:
        d = json.loads(body)
        msg = d['choices'][0]['message']
        print('  reply:', (msg.get('content') or '')[:120])
        print('  reasoning 长度:', len(msg.get('reasoning_content') or ''))
        print('  usage:', d.get('usage'))
    except Exception:
        print(body[:500])
else:
    print(body[:500])
