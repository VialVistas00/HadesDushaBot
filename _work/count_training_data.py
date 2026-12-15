# -*- coding: utf-8 -*-
"""清点：如果要训，现在手上到底有多少可用数据。"""
import collections, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BR = r'C:\qq-bridge'

# ── 1. 完整问答轮次（从 tool-calls 重建会话）────────────────────
p = os.path.join(BR, 'state', 'tool-calls.jsonl')
turns = collections.Counter()
sessions = collections.Counter()
sends = 0
recipes = 0
if os.path.isfile(p):
    cur = None
    for line in open(p, encoding='utf-8', errors='replace'):
        try:
            d = json.loads(line)
        except Exception:
            continue
        sid = d.get('sessionId')
        if sid:
            sessions[sid] += 1
        if d.get('type') != 'call':
            continue
        t = d.get('tool') or ''
        turns[t.split('__')[-1]] += 1
        if 'send_message' in t:
            sends += 1
        if 'hades_recipe' in t:
            recipes += 1

print('=== tool-calls.jsonl ===')
print('  会话数:', len(sessions))
print('  工具调用总数:', sum(turns.values()))
for k, v in turns.most_common(6):
    print(f'    {k}: {v}')
print('  发出的消息条数(=最多可用 SFT 样本数):', sends)

# ── 2. 群聊消息 ────────────────────────────────────────────────
act = os.path.join(BR, 'state', 'qq-activity.log')
n_msg = n_ask = 0
if os.path.isfile(act):
    for l in open(act, encoding='utf-8', errors='replace'):
        if '消息已入未读' in l:
            n_msg += 1
            if '@' in l:
                n_ask += 1
print('\n=== qq-activity.log ===')
print('  入站消息:', n_msg, ' 其中 @ 提问:', n_ask)

# ── 3. 归档 ────────────────────────────────────────────────────
print('\n=== 归档文件 ===')
for d in ('state', 'logs'):
    dp = os.path.join(BR, d)
    if not os.path.isdir(dp):
        continue
    for f in sorted(os.listdir(dp)):
        fp = os.path.join(dp, f)
        if os.path.isfile(fp) and os.path.getsize(fp) > 5000:
            print('  %-34s %8.1f KB' % (f, os.path.getsize(fp) / 1024))

# ── 4. 方法论里记录的人工修正 ──────────────────────────────────
kb = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
km = os.path.join(kb, 'KB_METHODOLOGY.md')
if os.path.exists(km):
    t = open(km, encoding='utf-8', errors='replace').read()
    print('\n=== KB_METHODOLOGY.md ===')
    print('  行数:', len(t.splitlines()), ' 字符:', len(t))
    print('  含「教训」:', t.count('教训'))
    print('  含「修正/勘误/错」:', t.count('修正') + t.count('勘误') + t.count('错'))

# ── 5. 结构化知识 ──────────────────────────────────────────────
lib = json.load(open(os.path.join(kb, 'index', 'recipe_lib.json'), encoding='utf-8'))
n_lib = sum(len(v) for v in lib.values())
n_alias = sum(len(r.get('aliases') or []) for v in lib.values() for r in v.values())
print('\n=== 结构化库 ===')
print('  recipe_lib 条目:', n_lib, ' 别名总数:', n_alias)

entries = os.path.join(kb, 'index', 'entries.jsonl')
n_ent = 0
if os.path.exists(entries):
    for line in open(entries, encoding='utf-8', errors='replace'):
        if '"zh-CN"' in line or '/zh-CN/' in line:
            n_ent += 1
print('  zh-CN 文本条目:', n_ent)
