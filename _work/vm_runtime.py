# -*- coding: utf-8 -*-
"""看 VM 上 DSH / bridge 的运行方式，供部署后重启使用。"""
import json, os, subprocess, sys

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

print('=== node processes ===')
out = subprocess.run(
    ['powershell', '-NoProfile', '-Command',
     "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | "
     "ForEach-Object { $_.ProcessId.ToString() + ' | ' + ($_.CommandLine -replace '\\s+',' ') }"],
    capture_output=True, text=True, timeout=30, encoding='utf-8', errors='replace')
for l in (out.stdout or '').splitlines():
    if l.strip():
        print(' ', l[:220])

print('\n=== listening ports (node/python) ===')
out = subprocess.run(
    ['powershell', '-NoProfile', '-Command',
     "Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -in 3000,3001,3100,49164,8137,8724 } | "
     "ForEach-Object { $_.LocalPort.ToString() + ' -> pid ' + $_.OwningProcess }"],
    capture_output=True, text=True, timeout=30, encoding='utf-8', errors='replace')
print(out.stdout.strip() or '(none)')

print('\n=== preset dir ===')
d = r'C:\qq-bridge\dsh\agent-presets\hades-qa'
for f in sorted(os.listdir(d)):
    p = os.path.join(d, f)
    print(f'  {f}  {os.path.getsize(p)} bytes')

print('\n=== start scripts ===')
for p in (r'C:\qq-bridge\start.bat', r'C:\qq-bridge\restart.bat'):
    if os.path.exists(p):
        print(f'--- {p} ---')
        print(open(p, encoding='utf-8', errors='replace').read()[:800])
