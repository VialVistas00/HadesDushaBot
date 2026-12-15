# -*- coding: utf-8 -*-
"""清理重复进程 + 检查 OneBot 连接 + 重启服务。"""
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


print('=== 1. 杀掉所有 hades_service ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    print('  kill', pid, run('taskkill /F /PID %s /T 2>&1' % pid, t=60)[:40])
time.sleep(5)
print('  剩余:', run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | Measure-Object).Count"'))
print('  GPU:', run('nvidia-smi --query-gpu=memory.used --format=csv,noheader'))

print('\n=== 2. OneBot 状态（桥接靠它收消息）===')
print(run('netstat -ano | findstr ":3000 :3001"'))
print(run('curl -s --max-time 8 -H "Authorization: Bearer REDACTED_BEARER" '
          'http://127.0.0.1:3000/get_status 2>&1')[:400])

print('\n=== 3. bridge 最后活动时间 ===')
print(run('powershell -NoProfile -Command "(Get-Item C:\\qq-bridge\\logs\\bridge.out).LastWriteTime"'))
print(run('powershell -NoProfile -Command "(Get-Item C:\\qq-bridge\\state\\tool-calls.jsonl -EA SilentlyContinue).LastWriteTime"'))

print('\n=== 4. 启动单实例服务 ===')
run('powershell -NoProfile -Command "Remove-Item D:\\models\\service.log -Force -EA SilentlyContinue"', t=30)
run('schtasks /run /tn HadesSvc 2>&1', t=60)
for i in range(24):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    if '"ok"' in h:
        print('  [%3ds] 就绪 %s' % ((i + 1) * 10, h[:60]))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))

print('\n=== 5. 确认只有一个进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { \'pid \' + $_.ProcessId }"'))
print(run('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'))
c.close()
