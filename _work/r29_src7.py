# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
files = [
    os.path.join(H1, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson'),
    os.path.join(H1, 'Game', 'Text', 'zh-CN', 'MiscText.zh-CN.sjson'),
    os.path.join(H1, 'Game', 'Text', 'zh-CN', 'MacroText.zh-CN.sjson'),
]
KEYS = ['BossDifficultyShrineUpgrade', 'HarpyDifficultyShrineUpgrade',
        'NoInvulnerabilityShrineUpgrade', 'EnemyDamageShrineUpgrade']

for fp in files:
    if not os.path.isfile(fp):
        print('!! missing', fp)
        continue
    t = open(fp, encoding='utf-8', errors='replace').read()
    print('=' * 78)
    print(os.path.basename(fp), len(t))
    for k in KEYS:
        idxs = [m.start() for m in re.finditer(re.escape(k), t)]
        if not idxs:
            continue
        print(f'-- {k}: {len(idxs)} hits')
        for s in idxs[:6]:
            ln = t[:s].count('\n') + 1
            # 打印该行及后 4 行
            lines = t[s:].split('\n')[:5]
            print(f'   line {ln}:')
            for l in lines:
                print('     ', l[:300])
