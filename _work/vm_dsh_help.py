# -*- coding: utf-8 -*-
import subprocess, sys
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

DSH = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'

for args in (['--help'],):
    cmd = [DSH] + args
    print('$', ' '.join(cmd))
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90,
                           encoding='utf-8', errors='replace', shell=True)
        print(r.stdout[:3000])
        if r.stderr.strip():
            print('--- stderr ---')
            print(r.stderr[:1500])
    except Exception as e:
        print('EXC', e)
