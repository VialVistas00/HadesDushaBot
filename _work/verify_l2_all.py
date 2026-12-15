# -*- coding: utf-8 -*-
"""拿完整块验证 L2 的 must_contain 是否真的存在于源码。"""
import json, os, re, sys
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
d = json.load(open(os.path.join(KB, 'eval', 'l2_numeric.json'), encoding='utf-8'))

ok = bad = 0
fails = []
for c in d['cases']:
    src = c['sources'][0]
    m = re.match(r'(hades\d) Scripts/(.+?):(\d+)', src)
    if not m:
        continue
    g, fn = m.group(1), m.group(2)
    # 从 answer_note 取字段名和值
    note = c['expected']['answer_note']
    mm = re.match(r'(\w+)\s*=\s*(\S+)', note)
    if not mm:
        continue
    field, val = mm.group(1), mm.group(2)

    # 直接扫文件找该字段是否出现在包含该值的 trait 块里
    p = os.path.join(KB, 'raw', g, 'Scripts', fn)
    text = open(p, encoding='utf-8', errors='ignore').read()
    # 用 must_contain 里的第一个值去搜原文
    pat = re.escape(field) + r'\s*=\s*' + re.escape(val.split('.')[0])
    if re.search(pat, text):
        ok += 1
    else:
        bad += 1
        if len(fails) < 10:
            fails.append((c['id'], c['question'][:26], field, val, fn))

print(f'字段+值 在源文件中出现: {ok} / {ok+bad}')
print(f'对不上的: {bad}')
for f in fails:
    print('  ✗', f)
