# -*- coding: utf-8 -*-
"""全链路检查：服务是否活着、GPU 状态、bridge 日志里的错误。"""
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


print('=== 1. 端口 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":8090 :3080 :3100 :3000 :8137"'))

print('\n=== 2. 本地服务健康 ===')
print(run('curl -s --max-time 6 http://127.0.0.1:8090/health') or '(无响应)')

print('\n=== 3. GPU ===')
print(run('nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader'))

print('\n=== 4. hades_service 进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { \'pid \' + $_.ProcessId + \'  RSS \' + [math]::Round($_.WorkingSetSize/1GB,1) + \'GB\' }"') or '(进程不在)')

print('\n=== 5. bridge 日志最后 25 行 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 25"')[:2500])

print('\n=== 6. 本地服务日志最后 20 行 ===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 20"')[:2000])
c.close()
