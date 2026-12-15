# -*- coding: utf-8 -*-
"""手动唤醒一次群会话，验证 hades-qa preset 能建会话、人格生效。"""
import json, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

tok = open(r'C:\qq-bridge\state\console-token', encoding='utf-8').read().strip()
BASE = 'http://127.0.0.1:3100'


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(BASE + path + '?token=' + tok, data=data,
                                 headers={'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8', 'replace'))


print('--- 记录日志起点 ---')
logp = r'C:\qq-bridge\state\bridge.log'
before = len(open(logp, encoding='utf-8', errors='replace').read().splitlines())
print('  当前', before, '行')

print('\n--- 手动唤醒 group:433850751 ---')
try:
    r = post('/api/socialV2/wake', {'key': 'group:433850751', 'reason': 'admin'})
    print(' ', json.dumps(r, ensure_ascii=False))
except Exception as e:
    print('  EXC', e)

print('\n--- 等 40s 让模型跑一轮 ---')
time.sleep(40)

print('\n--- 新增日志 ---')
lines = open(logp, encoding='utf-8', errors='replace').read().splitlines()
new = lines[before:]
print(f'  {len(new)} 行')
for l in new:
    print('  ', l[:190])

print('\n--- 有没有 preset / 会话错误 ---')
bad = [l for l in new if ('preset' in l and ('不在' in l or '拒绝' in l or '失败' in l or '异常' in l))
       or '创建会话' in l or '未挂载' in l]
print(f'  {len(bad)} 条')
for l in bad[:8]:
    print('  !', l[:190])
