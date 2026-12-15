# -*- coding: utf-8 -*-
"""确认当前实际链路：配置指向 vs 实际调用证据。"""
import json, os, sys, re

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


print('=== 1. bridge 配置指向 ===')
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/config.json', 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))
print('  dsh.baseUrl :', cfg['dsh'].get('baseUrl'))
print('  dsh.provider:', cfg['dsh'].get('provider'))
print('  dsh.model   :', cfg['dsh'].get('model'))

print('\n=== 2. bridge 日志里最近一次「已设置会话模型」 ===')
log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out | Select-String -Pattern \'已设置会话模型\' | Select-Object -Last 3"')
for l in log.splitlines():
    if '会话模型' in l:
        print(' ', l.strip()[:200])

print('\n=== 3. 本地服务实际收到的请求（这是硬证据）===')
reqs = run('powershell -NoProfile -Command "(Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\').Count"')
print('  累计请求数:', reqs.strip())
last = run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\' | Select-Object -Last 5"')
for l in last.splitlines():
    if '[req]' in l:
        print(' ', l.strip()[:170])

print('\n=== 4. 本地服务进程（占内存=模型在显存/内存里）===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { \'pid \' + $_.ProcessId + \'  RSS \' + [math]::Round($_.WorkingSetSize/1GB,1) + \' GB\' }"'))
print(run('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'))

print('\n=== 5. DSH 上配的 local-hades provider ===')
print(run('powershell -NoProfile -Command "Select-String -Path C:\\Users\\HPCT\\.dsh\\profiles\\web\\cordis.patch.yml -Pattern \'local-hades\' -Context 0,6 | Select-Object -First 1 | ForEach-Object { $_.Line; $_.Context.PostContext }"')[:500])
c.close()
