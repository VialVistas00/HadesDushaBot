# -*- coding: utf-8 -*-
"""查虚拟机上的 DSH 配置：模型 provider 在哪配的。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== DSH 装在哪 ===')
print(run('dir C:\\Users\\HPCT\\AppData\\Local\\Programs 2>nul | findstr /i dsh') or '(不在 Programs)')
print(run('where dsh 2>nul') or '(PATH 里没有)')

print('\n=== .dsh 目录 ===')
print(run('dir C:\\Users\\HPCT\\.dsh /b 2>nul') or '(没有 .dsh)')

print('\n=== profiles ===')
print(run('dir C:\\Users\\HPCT\\.dsh\\profiles /b 2>nul') or '(没有 profiles)')

print('\n=== web profile 内容 ===')
print(run('dir C:\\Users\\HPCT\\.dsh\\profiles\\web /b 2>nul') or '(没有 web)')

print('\n=== 跑着 dsh 的进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match \'dsh|DeepSeek\' } | Select-Object -First 3 | ForEach-Object { $_.ProcessId.ToString() + \' \' + $_.Name }"'))

print('\n=== 监听端口（DSH web 通常 3xxx）===')
print(run('netstat -ano | findstr LISTENING | findstr ":3"')[:600])
c.close()
