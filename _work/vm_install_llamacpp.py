# -*- coding: utf-8 -*-
"""虚拟机侧：装 llama.cpp（优先 winget，否则直接下 GitHub release）。"""
import os, subprocess, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def sh(cmd, t=600):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=t)
        return ((r.stdout or '') + (r.stderr or '')).strip()
    except Exception as e:
        return 'ERR ' + str(e)


print('=== winget 可用吗 ===')
print(sh('winget --version', t=60) or '(无 winget)')

print('\n=== 查 llama.cpp 包 ===')
print(sh('winget search ggml.llamacpp 2>&1', t=120)[:600])

print('\n=== 开始安装（可能几分钟）===')
out = sh('winget install --id ggml.llamacpp --accept-package-agreements '
         '--accept-source-agreements --disable-interactivity 2>&1', t=900)
print(out[-1500:])

print('\n=== 装到哪了 ===')
print(sh('where llama-server llama-cli 2>nul') or '(PATH 里没有)')
for base in (r'C:\Users\HPCT\AppData\Local\Microsoft\WinGet\Packages',
             r'C:\Program Files\llama.cpp', r'C:\Program Files\WinGet\Packages'):
    if os.path.isdir(base):
        for root, dirs, files in os.walk(base):
            for f in files:
                if f in ('llama-server.exe', 'llama-cli.exe'):
                    print('  ' + os.path.join(root, f))
