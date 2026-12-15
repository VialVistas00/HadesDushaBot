# -*- coding: utf-8 -*-
"""彻底清理后单进程启动，等日志出现 ready 再测。"""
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


print('=== 杀掉所有 hades_service 进程 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    print('  kill', pid, run('taskkill /F /PID %s /T 2>&1' % pid, t=60)[:40])
time.sleep(4)
print('  剩余:', run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | Measure-Object).Count"'))

print('\n=== 清日志 ===')
run('powershell -NoProfile -Command "Remove-Item D:\\models\\service.log -Force -EA SilentlyContinue"', t=30)

print('\n=== 启动（单实例）===')
print('  ', run('schtasks /run /tn HadesSvc 2>&1', t=60))

print('\n=== 等 ready（最多 4 分钟）===')
for i in range(24):
    time.sleep(10)
    log = run('powershell -NoProfile -Command "if(Test-Path D:\\models\\service.log){ (Get-Content D:\\models\\service.log | Where-Object { $_ -match \'ready|Traceback|Error|中文名|mine\' } | Select-Object -Last 2) -join \' | \' }else{\'-\'}"', t=30)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    print('  [%3ds] %s | %s' % ((i + 1) * 10, 'OK' if '"ok"' in h else '...', log.strip()[:120]))
    if 'ready' in log and '"ok"' in h:
        print('\n服务就绪')
        break
c.close()
