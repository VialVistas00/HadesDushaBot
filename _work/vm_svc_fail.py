# -*- coding: utf-8 -*-
"""查服务起不来的原因。"""
import os, sys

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


print('=== service.log 尾部 ===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 30"')[:2200])

print('\n=== 8090 端口 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":8090"') or '(未监听)')

print('\n=== 有没有 python 进程在跑 hades_service ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | ForEach-Object { $_.ProcessId.ToString() + \' \' + $_.CommandLine.Substring(0,[Math]::Min(70,$_.CommandLine.Length)) }"'))
c.close()
