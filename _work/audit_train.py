# -*- coding: utf-8 -*-
"""训练数据抽检：格式、重复、残留乱码、出处可核验性。"""
import json, os, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
P = os.path.join(KB, 'train', 'train_sft.jsonl')

rows = [json.loads(l) for l in open(P, encoding='utf-8')]
print('总数:', len(rows))

# 1. 重复
qs = Counter(r['question'] for r in rows)
dup = [(q, n) for q, n in qs.items() if n > 1]
print('重复问题:', len(dup), '（最多重复 %d 次）' % (max([n for _, n in dup]) if dup else 0))

# 2. 残留乱码 / 内部标识
BAD = ['\\Column', '\\n', '{', '}', 'Required', 'ThisRoom', 'False:',
       'EncountersCompleted', 'RoomsEntered', '▸']
bad_hits = []
for r in rows:
    a = r['answer']
    for b in BAD:
        if b in a:
            bad_hits.append((r['question'][:24], b, a[:60]))
            break
print('含残留标记:', len(bad_hits))
for x in bad_hits[:6]:
    print('   ✗', x)

# 3. 答案过短或空洞
short = [r for r in rows if len(r['answer']) < 40]
print('答案 <40 字:', len(short))

# 4. 出处形态
src_ok = sum(1 for r in rows if re.search(r'(\.lua|\.sjson|第 \d+)', (r['sources'] or [''])[0]))
print('出处可核验（带文件/行号）:', src_ok, '/', len(rows))

# 5. 问法多样性
tpl = Counter()
for r in rows:
    q = r['question']
    pat = re.sub(r'[\u4e00-\u9fffA-Za-z0-9]{2,}', 'X', q)
    tpl[pat] += 1
print('问法模板数:', len(tpl), '（最多的 3 种占 %s）' %
      [n for _, n in tpl.most_common(3)])

# 6. 答案长度分布
lens = sorted(len(r['answer']) for r in rows)
print('答案长度 中位 %d / P90 %d / 最长 %d' %
      (lens[len(lens) // 2], lens[int(len(lens) * .9)], lens[-1]))

# 7. 各类占比
k = Counter(r['kind'] for r in rows)
print('类型分布:', dict(k))

print('\n=== 人工抽检 20 条（随机）===')
import random
random.seed(5)
for r in random.sample(rows, 20):
    print('─' * 62)
    print('Q:', r['question'])
    print('A:', r['answer'].replace('\n', ' ⏎ ')[:200])
