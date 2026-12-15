# -*- coding: utf-8 -*-
import os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

for p in (r'C:\qq-bridge\state\bridge.log',
          r'C:\qq-bridge\state\bridge.log.1'):
    if not os.path.exists(p):
        print(p, 'MISSING')
        continue
    print('=' * 70)
    print(p, os.path.getsize(p), 'bytes, mtime',
          time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))))
    lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
    for l in lines[-22:]:
        print(' ', l[:200])
