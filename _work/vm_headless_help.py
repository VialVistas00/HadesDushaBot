# -*- coding: utf-8 -*-
import subprocess, sys
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

DSH = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'

for args in (['headless', '--help'], ['--profile', 'web', '--help']):
    print('$ dsh', ' '.join(args))
    r = subprocess.run([DSH] + args, capture_output=True, text=True, timeout=120,
                       encoding='utf-8', errors='replace', shell=True)
    print(r.stdout[:2500])
    if r.stderr.strip():
        print('--- stderr ---')
        print(r.stderr[:800])
    print('=' * 70)
