# -*- coding: utf-8 -*-
"""直接 kill 旧 bridge 并用计划任务拉起新的。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


# 1) 先确认要 kill 的是谁
print('=== kill 前的 bridge 进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' } | ForEach-Object { $_.ProcessId.ToString() + \'  \' + $_.CommandLine }"'))

# 2) 先建好启动任务（不跑），确保 kill 之后能马上拉起来
print('\n=== 创建启动任务（不执行）===')
run('schtasks /delete /tn HadesBridgeStart /f 2>nul', t=60)
print('  ', run('schtasks /create /tn HadesBridgeStart /tr "C:\\qq-bridge\\start-bridge.bat" /sc once /st 23:55 /f', t=60))

# 3) kill 旧进程
print('\n=== kill ===')
print('  ', run('taskkill /F /IM node.exe /FI "WINDOWTITLE eq x" 2>&1') or '(按 PID 处理)')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    print('  kill', pid, '->', run('taskkill /F /PID %s /T 2>&1' % pid, t=60))

time.sleep(3)
print('\n=== kill 后 ===')
print(run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' } | Measure-Object).Count"'))

# 4) 立即拉起
print('\n=== 启动新 bridge ===')
print('  ', run('schtasks /run /tn HadesBridgeStart 2>&1', t=60))

time.sleep(25)
print('\n=== 结果 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未监听)')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' } | ForEach-Object { \'pid \' + $_.ProcessId }"'))
print('\n=== 新日志 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 10"')[:1200])
c.close()
