# -*- coding: utf-8 -*-
"""Find hades-kb MCP config on the VM and show the env/token it uses."""
import os, re

ROOTS = [r'C:\qq-bridge', r'C:\Users\HPCT\.dsh', r'C:\Users\HPCT\.config']
SKIP = ('node_modules', '.git', '__pycache__', 'logs', 'state')

hits = []
for root in ROOTS:
    if not os.path.isdir(root):
        continue
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            if not fn.lower().endswith(('.json', '.yml', '.yaml', '.toml', '.env')):
                continue
            p = os.path.join(dirpath, fn)
            try:
                txt = open(p, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            if 'hades' in txt.lower():
                hits.append((p, txt))

print('found', len(hits), 'files mentioning hades')
for p, txt in hits[:6]:
    print('\n' + '=' * 70)
    print(p)
    # print lines around the match
    lines = txt.splitlines()
    for i, l in enumerate(lines):
        if 'hades' in l.lower():
            lo, hi = max(0, i - 4), min(len(lines), i + 8)
            for l2 in lines[lo:hi]:
                print('   ', l2[:160])
            print('    ...')
            break
