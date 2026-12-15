# -*- coding: utf-8 -*-
"""检查训练集 / 评估集是否重叠（防止数据泄漏）。"""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'

train = [json.loads(l) for l in open(os.path.join(KB, 'train', 'train_sft.jsonl'), encoding='utf-8')]
ev = json.load(open(os.path.join(KB, 'eval', 'eval_set.json'), encoding='utf-8'))['cases']

print('训练集:', len(train), ' 评估集:', len(ev))


def norm(s):
    return re.sub(r'[\s，。？！,.?!、：:]', '', s)


tq = {norm(t['question']) for t in train}
eq = {norm(c['question']) for c in ev}

# 1. 问题完全相同
same = tq & eq
print('\n问题完全相同:', len(same))
for x in list(same)[:8]:
    print('   ', x[:50])

# 2. 答案里出现评估集的关键锚（说明答的是同一件事）
by_layer = {}
for c in ev:
    keys = (c.get('expected') or {}).get('must_contain') or \
           (c.get('expected') or {}).get('must_contain_any') or []
    for k in keys:
        if len(k) >= 4:
            by_layer.setdefault(k, c['id'])

leak = []
for t in train:
    for k, cid in by_layer.items():
        if k in t['answer'] and k in t['question'] + t['answer']:
            # 同一知识点的不同问法不算泄漏；但同一道题必须排掉
            if norm(t['question']) in eq:
                leak.append((t['question'][:30], cid))
            break

print('\n需要排除的训练样本（与评估题同问）:', len(leak))
for x in leak[:6]:
    print('   ', x)

# 输出排除后的干净训练集
excluded = len(same)
clean = [t for t in train if norm(t['question']) not in eq]
out = os.path.join(KB, 'train', 'train_clean.jsonl')
with open(out, 'w', encoding='utf-8') as f:
    for t in clean:
        f.write(json.dumps(t, ensure_ascii=False) + '\n')
print('\n干净训练集:', len(clean), '→', out)
print('排除:', excluded)
