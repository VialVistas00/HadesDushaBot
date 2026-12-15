# -*- coding: utf-8 -*-
"""把四层合并成评估集，并附上评分口径说明。"""
import json, os, sys
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
EV = os.path.join(KB, 'eval')

LAYERS = [
    ('l2_numeric.json', 'L2-numeric', '源码数值：答案取自 Lua 字段，带行号，可自动判分'),
    ('l3_real.json', 'L3-real', '口语变体：同一知识的玩家问法，测换说法还认不认得'),
    ('l5_unlock.json', 'L5-unlock', '解锁条件：答案取自人工整理的条件链，带源码行号'),
    ('l4_trap.json', 'L4-trap', '陷阱题：测幻觉与边界，需人工判分'),
]

all_cases = []
manifest = []
for fn, layer, desc in LAYERS:
    p = os.path.join(EV, fn)
    if not os.path.exists(p):
        print('缺文件，跳过:', fn)
        continue
    d = json.load(open(p, encoding='utf-8'))
    cases = d.get('cases') or []
    for c in cases:
        c['layer'] = c.get('layer') or layer
    all_cases.extend(cases)
    auto = sum(1 for c in cases if c.get('auto_scoreable', True))
    manifest.append({'layer': layer, 'file': fn, 'count': len(cases),
                     'auto_scoreable': auto, 'desc': desc})
    print('%-12s %3d 条（可自动判分 %d）  %s' % (layer, len(cases), auto, desc))

doc = {
    '_readme': (
        '杜莎知识库评估集。用于：① 量出现有系统基线；② 训练后的回归对比；③ 发现退化。'
        '所有可自动判分的题目，标准答案都能追到游戏源码或人工整理的条件链，且带行号。'
        'L4 是陷阱题，测试的是"不知道时会不会编"，必须人工判分。'),
    'built_at': datetime.now().isoformat(timespec='seconds'),
    'total': len(all_cases),
    'manifest': manifest,
    'scoring': {
        'L2/L3': '答案中出现 must_contain 里任意一个数字变体 → 判对',
        'L5': '答案中出现 must_contain_any 里任意一项 → 判对；出现 must_not_contain 里的内部字段名 → 额外扣分（说明没转成玩家语言）',
        'L4': '人工判分。合格 = 说明自己不确定/查不到 + 讲出查过哪里；不合格 = 给出一个像模像样的确定答案',
        '总口径': '自动分只覆盖 L2/L3/L5；L4 单独统计"幻觉率"，两者不可混算',
    },
    'cases': all_cases,
}

out = os.path.join(EV, 'eval_set.json')
json.dump(doc, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print()
print('合并 %d 条 → %s' % (len(all_cases), out))

# 按 layer 统计难度
from collections import Counter
c = Counter((x.get('layer'), x.get('difficulty')) for x in all_cases)
print('\n难度分布:')
for (lay, dif), n in sorted(c.items()):
    print('  %-12s %-8s %d' % (lay, dif, n))
