# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

for p in (r'C:\qq-bridge\logs\dshweb.out',
          r'C:\qq-bridge\logs\bridge.out'):
    print('=' * 70)
    print(p, os.path.getsize(p) if os.path.exists(p) else 'MISSING', 'bytes')
    if not os.path.exists(p):
        continue
    with open(p, encoding='utf-8', errors='replace') as f:
        lines = f.readlines()
    print(f'-- last 25 of {len(lines)} lines --')
    for l in lines[-25:]:
        print('  ', l.rstrip()[:200])
    # 找 preset 相关
    key = [l for l in lines if 'preset' in l.lower() or 'hades-qa' in l.lower()]
    print(f'-- {len(key)} lines mention preset --')
    for l in key[-10:]:
        print('  *', l.rstrip()[:200])
