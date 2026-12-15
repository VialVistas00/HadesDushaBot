# -*- coding: utf-8 -*-
"""部署杜莎 persona 到 VM，带时间戳备份。"""
import os, shutil, sys, time
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

D = r'C:\qq-bridge\dsh\agent-presets\hades-qa'
SRC = r'C:\Users\HPCT\dusa'
ts = time.strftime('%Y%m%d-%H%M%S')

target = os.path.join(D, 'agent.cordis.yml')
bak = os.path.join(D, f'agent.cordis.yml.bak-pre-dusa-{ts}')
shutil.copy2(target, bak)
print('backup ->', os.path.basename(bak))

for name in ('agent.cordis.yml', 'preset.yml'):
    src = os.path.join(SRC, name)
    if not os.path.exists(src):
        print('MISSING', src)
        continue
    dst = os.path.join(D, name)
    old = os.path.getsize(dst) if os.path.exists(dst) else 0
    shutil.copy2(src, dst)
    print(f'{name}: {old} -> {os.path.getsize(dst)} bytes')

print('\n--- 现在的 preset ---')
print(open(os.path.join(D, 'preset.yml'), encoding='utf-8').read())
print(f'persona 文件 {os.path.getsize(target)} bytes')
