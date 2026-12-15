# -*- coding: utf-8 -*-
"""用 dsh --dump-config 看合成后的 profile 里到底有没有 preset-hades-qa。"""
import re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

DSH = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'

print('$ dsh --profile web --dump-config')
r = subprocess.run([DSH, '--profile', 'web', '--dump-config'],
                   capture_output=True, text=True, timeout=180,
                   encoding='utf-8', errors='replace', shell=True)
out = r.stdout or ''
err = r.stderr or ''
print('stdout', len(out), 'chars; stderr', len(err), 'chars')

print('\n=== 包含 hades / preset 的行 ===')
for l in out.splitlines():
    if 'preset' in l.lower() or 'hades' in l.lower():
        print(' ', l[:200])

if err.strip():
    print('\n=== stderr (前 30 行) ===')
    for l in err.splitlines()[:30]:
        print(' ', l[:200])
