# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H2 = r'D:\hades-kb\raw\hades2'
print('=== hades2/Game tree ===')
for dirpath, dirnames, filenames in os.walk(os.path.join(H2, 'Game')):
    rel = os.path.relpath(dirpath, H2)
    for fn in filenames[:30]:
        print(' ', rel, fn, os.path.getsize(os.path.join(dirpath, fn)))

print()
print('=== hades2/audiover, packagever ===')
for d in ('audiover 9', 'packagever 9'):
    p = os.path.join(H2, d)
    if os.path.isdir(p):
        for f in sorted(os.listdir(p))[:20]:
            print(' ', d, f, os.path.getsize(os.path.join(p, f)))
