# -*- coding: utf-8 -*-
"""确认 bot 实际发出的消息文本存在 tool-calls.jsonl 的哪个工具调用里。"""
import collections, json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\数据文件\项目\Hades杜莎bot\_work\vm-logs\tool-calls.jsonl'
tools = collections.Counter()
send_samples = []
for l in open(P, encoding='utf-8', errors='replace'):
    try:
        d = json.loads(l)
    except Exception:
        continue
    if d.get('type') != 'call':
        continue
    t = d.get('tool') or ''
    tools[t] += 1
    if 'send' in t or 'reply' in t:
        try:
            a = json.loads(d.get('args') or '{}')
        except Exception:
            a = {}
        msg = a.get('message') or a.get('text') or ''
        if msg and len(send_samples) < 4:
            send_samples.append((t, str(msg)[:220]))

print('工具调用分布:')
for t, n in tools.most_common():
    print(f'  {t}: {n}')

print('\n发送类调用样本:')
for t, m in send_samples:
    print(f'  [{t}] {m}')
