# -*- coding: utf-8 -*-
import os, subprocess, sys
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

for p in (r'C:\qq-bridge\start-dshweb.bat', r'C:\qq-bridge\start-dsh.bat'):
    if os.path.exists(p):
        print(f'=== {p} ===')
        print(open(p, encoding='utf-8', errors='replace').read()[:1200])

print('=== DSH CLI candidates ===')
for p in (r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin',
          r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli'):
    if os.path.isdir(p):
        print(p, '->', sorted(os.listdir(p))[:12])

print('\n=== which dsh ===')
out = subprocess.run(['where', 'dsh'], capture_output=True, text=True, timeout=20,
                     encoding='utf-8', errors='replace')
print(out.stdout.strip() or '(not on PATH)')
print(out.stderr.strip()[:200] if out.stderr else '')
