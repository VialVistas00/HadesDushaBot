# -*- coding: utf-8 -*-
"""深挖两个故障：402 余额不足 + qq-chat preset 缺失。只看不改。"""
import os, io, sys, json, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BRIDGE = r'C:\qq-bridge'
STATE = os.path.join(BRIDGE, 'state')

def masked(v):
    if not isinstance(v, str):
        return v
    if len(v) <= 10:
        return v
    return v[:6] + '…' + v[-4:]

print('=== config.json（脱敏）===')
p = os.path.join(BRIDGE, 'config.json')
cfg = json.load(open(p, encoding='utf-8'))
def walk(o, pre=''):
    if isinstance(o, dict):
        for k, v in o.items():
            key = (pre + '.' + k).lstrip('.')
            if isinstance(v, (dict, list)):
                walk(v, key)
            elif any(s in k.lower() for s in ('token', 'key', 'secret', 'password')):
                print(f'  {key} = {masked(v)!r}')
            else:
                print(f'  {key} = {v!r}')
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f'{pre}[{i}]')
walk(cfg)

print()
print('=== bridge.log 里 402 / 余额 / 报错 统计 ===')
log = os.path.join(STATE, 'bridge.log')
t = open(log, encoding='utf-8', errors='ignore').read()
lines = t.split('\n')
errs = [l for l in lines if '402' in l or 'Insufficient' in l or '出错' in l]
print(f'  报错行数 {len(errs)}')
for l in errs[-15:]:
    print('   ', l.strip()[:180])

print()
print('=== 各类告警计数 ===')
for pat, label in ((r'preset "qq-chat"', 'qq-chat preset 缺失'),
                   (r'Insufficient Balance', '余额不足 402'),
                   (r'黑话学习会话创建失败', '黑话学习失败'),
                   (r'已挂载 preset', 'preset 挂载成功日志'),
                   (r'hades-qa', 'hades-qa 出现')):
    n = len(re.findall(pat, t))
    print(f'  {label}: {n}')

print()
print('=== 最后一次成功调用模型的时间（tool-calls 里最近的 recipe/search）===')
tc = os.path.join(STATE, 'tool-calls.jsonl')
rows = []
with open(tc, encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
print('  总记录', len(rows))
for tool_key in ('hades_recipe', 'hades_search', 'qq_send_message'):
    hit = [d for d in rows if tool_key in (d.get('tool') or '')]
    if hit:
        print(f'  {tool_key}: {len(hit)} 条，最后 {hit[-1].get("time")}')
