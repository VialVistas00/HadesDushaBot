# -*- coding: utf-8 -*-
"""
建「中文 DisplayName → 条目 Id」倒排索引。

为什么需要：mine 之前只能靠 term_map（阿瑞斯→Ares）和英文标识符生候选，
拿不到 AresShoutTrait 这种真正能查源码的 id，于是一路挖到 MoneyDrop 这种无关条目上。

有了这个索引，「阿瑞斯之援」能直接落到 AresShoutTrait。

产物：index/name_index.json
  { "hades1": { "阿瑞斯之援": ["AresShoutTrait"], ... }, ... }
"""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
ENTRIES = os.path.join(KB, 'index', 'entries.jsonl')
OUT = os.path.join(KB, 'index', 'name_index.json')

TAG = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')
DISP = re.compile(r'DisplayName:\s*([^|\\\n]+)')

idx = {}
n_ok = 0
for line in open(ENTRIES, encoding='utf-8', errors='replace'):
    try:
        d = json.loads(line)
    except Exception:
        continue
    if '/zh-CN/' not in (d.get('file') or ''):
        continue
    text = TAG.sub(' ', d.get('text') or '')
    m = DISP.search(text)
    if not m:
        continue
    name = m.group(1).strip()
    name = re.sub(r'\s{2,}', ' ', name)
    if not (2 <= len(name) <= 30):
        continue
    if name.isascii():
        continue
    eid = d.get('id')
    if not eid:
        continue
    bucket = idx.setdefault(d['game'], {})
    lst = bucket.setdefault(name, [])
    if eid not in lst:
        lst.append(eid)
        n_ok += 1

# 单条名字太多义的截断（保留前 6 个，够用了）
for g in idx:
    for k in list(idx[g]):
        if len(idx[g][k]) > 6:
            idx[g][k] = idx[g][k][:6]

json.dump(idx, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('名字索引: %d 个唯一中文名, %d 条映射' %
      (sum(len(v) for v in idx.values()), n_ok))
print('文件大小: %.1f KB' % (os.path.getsize(OUT) / 1024))

for g in idx:
    print('  %s: %d 个名字' % (g, len(idx[g])))

# 抽查
for probe in ('阿瑞斯之援', '阿喀琉斯形态', '危险爆破', '海拉形态', '纱线', '阿里阿德涅的纱线'):
    for g in ('hades1', 'hades2'):
        if probe in idx.get(g, {}):
            print('  %-12s [%s] → %s' % (probe, g, idx[g][probe][:3]))
