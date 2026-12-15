# -*- coding: utf-8 -*-
"""VM 侧诊断：进程、端口、日志。"""
import os, subprocess, sys

KB = r'D:\hades-kb'

print('--- python processes ---')
try:
    out = subprocess.run(
        ['powershell', '-NoProfile', '-Command',
         "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
         "ForEach-Object { $_.ProcessId.ToString() + ' | ' + $_.CommandLine }"],
        capture_output=True, text=True, timeout=30, encoding='utf-8', errors='replace')
    print(out.stdout or '(none)')
except Exception as e:
    print('ERR', e)

print('--- port 8137 ---')
try:
    out = subprocess.run(['powershell', '-NoProfile', '-Command',
                          "Get-NetTCPConnection -LocalPort 8137 -ErrorAction SilentlyContinue | "
                          "ForEach-Object { $_.State.ToString() + ' ' + $_.OwningProcess }"],
                         capture_output=True, text=True, timeout=30,
                         encoding='utf-8', errors='replace')
    print(out.stdout.strip() or '(nothing listening)')
except Exception as e:
    print('ERR', e)

for name in ('kb.out', 'kb.err'):
    p = os.path.join(KB, '_work', name)
    print(f'--- {name} ---')
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        for l in lines[-25:]:
            print('  ', l.rstrip())
    else:
        print('   (missing)')
