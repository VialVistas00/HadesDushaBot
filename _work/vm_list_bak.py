# -*- coding: utf-8 -*-
"""还原 bridge.js 到原版，确认没有残留改动。"""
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


print('=== 现有备份（按时间）===')
print(run('powershell -NoProfile -Command "Get-ChildItem C:\\qq-bridge\\src\\bridge.js.bak* | Sort-Object LastWriteTime | ForEach-Object { $_.LastWriteTime.ToString(\'HH:mm:ss\') + \'  \' + [math]::Round($_.Length/1KB,0) + \' KB  \' + $_.Name }"'))

print('\n=== 当前 bridge.js 是否含我的改动 ===')
print(run('powershell -NoProfile -Command "Select-String -Path C:\\qq-bridge\\src\\bridge.js -Pattern \'local-hades|socialCfgForPlan|startsWith\\(\'local\' | Select-Object -First 6 | ForEach-Object { $_.LineNumber.ToString() + \': \' + $_.Line.Trim().Substring(0,[Math]::Min(110,$_.Line.Trim().Length)) }"') or '(没有残留)')
c.close()
