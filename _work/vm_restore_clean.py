# -*- coding: utf-8 -*-
"""还原 bridge.js 到原版并重启验证。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


CLEAN = 'C:\\qq-bridge\\src\\bridge.js.bak-before-local-20261127-223218'
TARGET = 'C:\\qq-bridge\\src\\bridge.js'

print('=== 还原 ===')
print(run('powershell -NoProfile -Command "Copy-Item -Path \'%s\' -Destination \'%s\' -Force; '
          '(Get-Item \'%s\').Length.ToString() + \' bytes\'" ' % (CLEAN, TARGET, TARGET), t=120))

print('\n=== 确认没有我的改动残留 ===')
r = run('powershell -NoProfile -Command "$c = Get-Content C:\\qq-bridge\\src\\bridge.js -Raw; '
        'if($c -match \'local-hades\'){\'!!! 还有 local-hades\'}else{\'干净：无 local-hades\'}; '
        'if($c -match \'socialCfgForPlan\'){\'!!! 还有 socialCfgForPlan\'}else{\'干净：无 socialCfgForPlan\'}"')
print(r)

print('\n=== 语法检查 ===')
print(run('"C:\\Program Files\\nodejs\\node.exe" --check C:\\qq-bridge\\src\\bridge.js 2>&1')[:400] or '(通过)')

print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')
print('\n=== 日志 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 8"')[:800])
c.close()
