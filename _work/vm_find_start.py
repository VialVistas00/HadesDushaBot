# -*- coding: utf-8 -*-
"""找 bridge 的启动方式，重启它让新 config 生效。"""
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


print('=== bridge 启动脚本 ===')
print(run('dir C:\\qq-bridge\\*.bat 2>nul'))
print(run('type C:\\qq-bridge\\start-bridge.bat 2>nul')[:600] or '(没有 start-bridge.bat)')

print('\n=== 当前 bridge 进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | ForEach-Object { $_.ProcessId.ToString() + \'  \' + $_.CommandLine.Substring(0,[Math]::Min(100,$_.CommandLine.Length)) }"'))

print('\n=== 计划任务（看有没有注册自启）===')
print(run('schtasks /query /fo LIST 2>nul | findstr /i "bridge dsh qq"') or '(没有相关任务)')
c.close()
