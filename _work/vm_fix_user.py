# -*- coding: utf-8 -*-
"""
根因：之前用 schtasks /ru SYSTEM 启动 DSH，SYSTEM 账户的 ~ 是
C:\\Windows\\system32\\config\\systemprofile，DSH_HOME 就读不到
C:\\Users\\HPCT\\.dsh\\profiles\\web\\cordis.patch.yml，于是只剩内置 preset。

修法：用 WMI Win32_Process.Create 以**当前登录用户（HPCT）**身份创建进程。
WMI 创建的进程不属于 SSH 会话的 job object，会话断开也不会被杀。
"""
import json, os, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

DSH_CMD = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'


def ps(cmd, t=120):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd],
                       capture_output=True, text=True, timeout=t,
                       encoding='utf-8', errors='replace')
    return ((r.stdout or '') + (r.stderr or '')).strip()


print('=== 0. 清掉 SYSTEM 计划任务 ===')
print(ps('schtasks /end /tn HadesDshWeb 2>&1 | Out-Null; schtasks /delete /tn HadesDshWeb /f 2>&1 | Out-Null; schtasks /end /tn HadesBridge 2>&1 | Out-Null; schtasks /delete /tn HadesBridge /f 2>&1 | Out-Null; "ok"'))

print('\n=== 1. 停现有 DSH / bridge ===')
print(ps("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and "
         "($_.CommandLine -match 'runtime\\\\cli\\\\bin' -or $_.CommandLine -like '*bridge.js*') } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; "
         "'killed ' + $_.ProcessId + ' (' + $_.Name + ')' }"))
time.sleep(4)

print('\n=== 2. 以 HPCT 身份起 DSH web ===')
dsh_ln = (
    'cmd.exe /c "cd /d C:\\qq-bridge && '
    f'\\"{DSH_CMD}\\" web --port 3080 --host 127.0.0.1 --no-open '
    '> C:\\qq-bridge\\logs\\dshweb.out 2>&1"'
)
r = ps(f"Invoke-CimMethod -ClassName Win32_Process -MethodName Create "
       f"-Arguments @{{CommandLine='{dsh_ln}'}} | "
       "ForEach-Object { 'ReturnValue=' + $_.ReturnValue + ' pid=' + $_.ProcessId }")
print(r)
time.sleep(26)

print('\n=== 3. dshweb.out ===')
print(open(r'C:\qq-bridge\logs\dshweb.out', encoding='utf-8', errors='replace').read()[-300:])

print('\n=== 4. 以 HPCT 身份起 bridge ===')
br_ln = 'cmd.exe /c "cd /d C:\\qq-bridge && node src\\bridge.js >> C:\\qq-bridge\\logs\\bridge.stdout 2>&1"'
r = ps(f"Invoke-CimMethod -ClassName Win32_Process -MethodName Create "
       f"-Arguments @{{CommandLine='{br_ln}'}} | "
       "ForEach-Object { 'ReturnValue=' + $_.ReturnValue + ' pid=' + $_.ProcessId }")
print(r)
time.sleep(24)

print('\n=== 5. 进程与属主 ===')
print(ps("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and "
         "($_.CommandLine -match 'runtime\\\\cli\\\\bin' -or $_.CommandLine -like '*bridge.js*') } | "
         "ForEach-Object { $o = Invoke-CimMethod -InputObject $_ -MethodName GetOwner; "
         "'pid=' + $_.ProcessId + ' owner=' + $o.User }"))

print('\n=== 6. preset 列表 ===')
tok = open(r'C:\qq-bridge\state\console-token', encoding='utf-8').read().strip()
import urllib.request
try:
    with urllib.request.urlopen(f'http://127.0.0.1:3100/api/presets?token={tok}', timeout=10) as r2:
        d = json.loads(r2.read().decode('utf-8', 'replace'))
    ids = [p.get('id') for p in (d.get('presets') or [])]
    print('  presets:', ids)
    print('  含 hades-qa:', 'hades-qa' in ids)
except Exception as e:
    print('  EXC', e)
