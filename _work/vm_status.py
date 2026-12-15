# -*- coding: utf-8 -*-
"""检查 DSH web / bridge / kb 三方存活状态。"""
import json, subprocess, sys, urllib.request
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass


def sh(cmd):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd],
                       capture_output=True, text=True, timeout=40,
                       encoding='utf-8', errors='replace')
    return (r.stdout or '').strip()


print('=== ports ===')
print(sh("Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -in 3080,3100,3000,3001,8137 } | "
         "ForEach-Object { $_.LocalPort.ToString() + ' pid=' + $_.OwningProcess } | Sort-Object") or '(none)')

print('\n=== dsh web proc ===')
print(sh("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine -match 'runtime\\\\cli\\\\bin' } | "
         "ForEach-Object { 'pid=' + $_.ProcessId }") or '(none)')

print('\n=== bridge proc ===')
print(sh("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -match 'src\\\\bridge\\.js' } | "
         "ForEach-Object { 'pid=' + $_.ProcessId }") or '(none)')

print('\n=== http checks ===')
for name, url in (('kb 8137', 'http://127.0.0.1:8137/health'),
                  ('dsh web 3080', 'http://127.0.0.1:3080/')):
    try:
        with urllib.request.urlopen(url, timeout=6) as r:
            print(f'  {name}: {r.status}')
    except Exception as e:
        print(f'  {name}: FAIL {type(e).__name__} {e}')

print('\n=== scheduled tasks ===')
print(sh("schtasks /query /tn HadesDshWeb /fo LIST 2>&1 | Select-String -Pattern 'Status|状态|任务名|TaskName'") or '(no task)')
