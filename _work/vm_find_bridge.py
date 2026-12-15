# -*- coding: utf-8 -*-
"""看虚拟机上 bridge 的模型配置段（700-760 行）。"""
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


print('=== bridge 在虚拟机的位置 ===')
print(run('dir C:\\qq-bridge\\src\\bridge.js 2>nul') or '(不在 C:\\qq-bridge)')
print(run('dir C:\\qq-bridge /b 2>nul') or '(目录不存在)')

print('\n=== 找 bridge.js ===')
print(run('powershell -NoProfile -Command "Get-ChildItem C:\\ -Recurse -Filter bridge.js -Depth 4 -EA SilentlyContinue | Select-Object -First 3 -ExpandProperty FullName"'))

print('\n=== bridge 进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | ForEach-Object { $_.ProcessId.ToString() + \' \' + $_.CommandLine.Substring(0,[Math]::Min(90,$_.CommandLine.Length)) }"'))
c.close()
