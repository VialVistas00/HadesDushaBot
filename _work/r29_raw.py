# -*- coding: utf-8 -*-
import os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

RAW = r'D:\hades-kb\raw'
for g in sorted(os.listdir(RAW)):
    p = os.path.join(RAW, g)
    if not os.path.isdir(p):
        print(g, '(file)')
        continue
    print('==', g)
    for sub in sorted(os.listdir(p))[:20]:
        sp = os.path.join(p, sub)
        if os.path.isdir(sp):
            n = len(os.listdir(sp))
            print('   ', sub, f'({n} files)')
        else:
            print('   ', sub, os.path.getsize(sp))
