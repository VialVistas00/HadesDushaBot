# -*- coding: utf-8 -*-
"""重启 DSH web + bridge，然后检查 preset 是否可用。"""
import json, os, re, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def sh(cmd, t=120):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd],
                       capture_output=True, text=True, timeout=t,
                       encoding='utf-8', errors='replace')
    return ((r.stdout or '') + (r.stderr or '')).strip()


print('=== 1. 停 DSH web ===')
print(sh("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine -match 'runtime\\\\cli\\\\bin' } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; 'killed ' + $_.ProcessId }"))
time.sleep(4)

print('\n=== 2. 起 DSH web ===')
sh('schtasks /end /tn HadesDshWeb 2>&1 | Out-Null')
print(sh('schtasks /run /tn HadesDshWeb 2>&1'))
time.sleep(24)

print('\n=== 3. dshweb.out ===')
print(open(r'C:\qq-bridge\logs\dshweb.out', encoding='utf-8', errors='replace').read()[-400:])

print('\n=== 4. 重启 bridge ===')
print(sh("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -like '*bridge.js*' } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; 'killed ' + $_.ProcessId }"))
time.sleep(4)
print(sh('schtasks /end /tn HadesBridge 2>&1 | Out-Null; schtasks /run /tn HadesBridge 2>&1'))
time.sleep(26)

print('\n=== 5. bridge 进程 ===')
print(sh("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -like '*bridge.js*' } | "
         "ForEach-Object { 'pid=' + $_.ProcessId }") or '(none)')

print('\n=== 6. bridge.log 尾部 ===')
p = r'C:\qq-bridge\state\bridge.log'
lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
for l in lines[-20:]:
    print(' ', l[:190])

print('\n=== 7. 有没有 preset 相关报错 ===')
bad = [l for l in lines if 'preset' in l and ('不在' in l or '拒绝' in l or '失败' in l)]
print(f'  {len(bad)} 条')
for l in bad[-4:]:
    print('  !', l[:190])
