# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\hades-kb\raw\hades1'
KEYS = ['BossDifficultyShrineUpgrade', 'HarpyDifficultyShrineUpgrade',
        'NoInvulnerabilityShrineUpgrade', 'LockKeys', 'MetaUpgradeLockOrder']

hits = {k: [] for k in KEYS}
scanned = 0
for dirpath, dirnames, filenames in os.walk(ROOT):
    for fn in filenames:
        if not fn.lower().endswith(('.lua', '.txt', '.json')):
            continue
        fp = os.path.join(dirpath, fn)
        try:
            t = open(fp, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        scanned += 1
        for k in KEYS:
            if k not in t:
                continue
            for m in re.finditer(re.escape(k), t):
                ln = t[:m.start()].count('\n') + 1
                line = t.split('\n')[ln - 1].strip()[:150]
                hits[k].append((os.path.relpath(fp, ROOT), ln, line))

print('scanned files:', scanned)
for k in KEYS:
    print()
    print('###', k, f'({len(hits[k])} hits)')
    seen = set()
    for f, ln, line in hits[k][:40]:
        key = (f, line)
        if key in seen:
            continue
        seen.add(key)
        print(f'  {f}:{ln}  {line}')
