# -*- coding: utf-8 -*-
"""按正确姿势重启：DSH 用 HPCT 身份（WMI），bridge 随后。然后验 preset 与工具清单。"""
import json, subprocess, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def ps(cmd, t=150):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd],
                       capture_output=True, text=True, timeout=t,
                       encoding='utf-8', errors='replace')
    return ((r.stdout or '') + (r.stderr or '')).strip()


print('=== 1. 停 DSH 与 bridge ===')
print(ps("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and "
         "($_.CommandLine -match 'runtime\\\\cli\\\\bin' -or $_.CommandLine -like '*bridge.js*') } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; "
         "'killed ' + $_.ProcessId }"))
time.sleep(5)

print('\n=== 2. 以 HPCT 身份起 DSH ===')
print(ps("Invoke-CimMethod -ClassName Win32_Process -MethodName Create "
         "-Arguments @{CommandLine='cmd.exe /c C:\\qq-bridge\\start-dshweb.bat'} | "
         "ForEach-Object { 'ret=' + $_.ReturnValue }"))
time.sleep(28)

print('\n=== 3. dshweb.out ===')
print(open(r'C:\qq-bridge\logs\dshweb.out', encoding='utf-8', errors='replace').read()[-260:])

print('\n=== 4. 起 bridge（HPCT）===')
print(ps("Invoke-CimMethod -ClassName Win32_Process -MethodName Create "
         "-Arguments @{CommandLine='cmd.exe /c \"cd /d C:\\qq-bridge && node src\\bridge.js >> C:\\qq-bridge\\logs\\bridge.stdout 2>&1\"'} | "
         "ForEach-Object { 'ret=' + $_.ReturnValue }"))
time.sleep(24)

print('\n=== 5. 属主检查 ===')
print(ps("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and "
         "($_.CommandLine -match 'runtime\\\\cli\\\\bin' -or $_.CommandLine -like '*bridge.js*') } | "
         "ForEach-Object { $o = Invoke-CimMethod -InputObject $_ -MethodName GetOwner; "
         "'pid=' + $_.ProcessId + ' owner=' + $o.User }"))

print('\n=== 6. preset ===')
tok = open(r'C:\qq-bridge\state\console-token', encoding='utf-8').read().strip()
try:
    with urllib.request.urlopen(f'http://127.0.0.1:3100/api/presets?token={tok}', timeout=10) as r:
        d = json.loads(r.read().decode('utf-8', 'replace'))
    ids = [p.get('id') for p in (d.get('presets') or [])]
    print('  ', ids, '| hades-qa:', 'hades-qa' in ids)
except Exception as e:
    print('  EXC', e)

print('\n=== 7. bridge.log 尾部 ===')
lines = open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='replace').read().splitlines()
for l in lines[-8:]:
    print('  ', l[:170])
