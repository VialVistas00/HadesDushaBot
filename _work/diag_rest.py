# -*- coding: utf-8 -*-
"""诊断剩余失败：是名字没命中，还是数值在嵌套结构里。"""
import json, os, re, sys
sys.path.insert(0, r'D:\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

KB = r'D:\hades-kb'
es = json.load(open(os.path.join(KB, 'eval', 'eval_set.json'), encoding='utf-8'))
base = json.load(open(os.path.join(KB, 'eval', 'baseline.json'), encoding='utf-8'))
cmap = {c['id']: c for c in es['cases']}
bad = [r['id'] for r in base['details'] if not r['answer_hit'] and not r['mine_hit']]

for cid in bad[:9]:
    c = cmap[cid]
    if not c:
        continue
    src = (c.get('sources') or [''])[0]
    note = c['expected'].get('answer_note', '')
    print('=' * 70)
    print('%s  %s' % (cid, c['question']))
    print('   期望 %s' % note)
    print('   出处 %s' % src)

    nh = mine.name_hits(c['question'], c.get('game'))
    print('   名字命中: %s' % (nh[:4] or '（无）'))

    # 直接看目标 trait 的完整块里有没有这个字段
    m = re.match(r'(hades\d) Scripts/(.+?):(\d+)', src)
    if not m:
        continue
    g, fn = m.group(1), m.group(2)
    p = os.path.join(KB, 'raw', g, 'Scripts', fn)
    if not os.path.exists(p):
        print('   文件不存在')
        continue
    # 从 answer_note 拿字段名
    fm = re.match(r'(\w+)', note)
    fld = fm.group(1) if fm else '?'
    text = open(p, encoding='utf-8', errors='ignore').read()

    # 该字段在文件里出现几次、什么形态
    occ = re.findall(r'\b' + re.escape(fld) + r'\s*=\s*([^\n]{0,40})', text)
    print('   字段 %s 在文件中出现 %d 次，样本: %s' % (fld, len(occ), occ[:3]))

    # 目标 trait 名（从来源行附近找）
    line = int(m.group(3))
    lines = text.splitlines()
    tgt = None
    for i in range(max(0, line - 4), min(len(lines), line + 2)):
        mm = re.match(r'\s*([A-Z][A-Za-z0-9_]+)\s*=\s*$', lines[i])
        if mm:
            tgt = mm.group(1)
            break
    print('   目标 trait: %s' % tgt)
    if tgt:
        blk = mine._block_of(text, tgt)
        if blk:
            got = mine.grab_fields(blk, mine.NUMERIC_FIELDS)
            print('   grab_fields 抽到: %s' % (got or '（空）'))
            # 看块里有没有该字段
            if fld in blk:
                idx = blk.find(fld)
                print('   块内片段: ...%s...' % blk[max(0, idx - 20):idx + 60].replace('\n', ' '))
