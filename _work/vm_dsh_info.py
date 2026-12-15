# -*- coding: utf-8 -*-
"""确认虚拟机 DSH 的启动方式、当前状态、以及 config.json 现状。"""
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


print('=== DSH 进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match \'dsh|DeepSeek\' } | Select-Object -First 4 | ForEach-Object { $_.ProcessId.ToString() + \'  \' + $_.Name + \'  \' + $_.CommandLine.Substring(0,[Math]::Min(70,$_.CommandLine.Length)) }"') or '(没有)')

print('\n=== 启动脚本 ===')
print(run('dir C:\\qq-bridge\\start-dshweb.bat 2>nul') or '(没有 start-dshweb.bat)')
print(run('type C:\\qq-bridge\\start-dshweb.bat 2>nul')[:600] or '')

print('\n=== DSH 端口 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":3080 :3100 :3000 :8137 :8090"'))

print('\n=== bridge config.json 的 dsh 段 ===')
P = 'C:/qq-bridge/config.json'
sftp = c.open_sftp()
try:
    with sftp.open('/' + P, 'r') as f:
        import json
        cfg = json.loads(f.read().decode('utf-8', 'replace'))
    print('  dsh 段:', json.dumps(cfg.get('dsh', {}), ensure_ascii=False, indent=2))
    print('  agentPreset:', cfg.get('agentPreset'))
except Exception as e:
    print('  读失败:', e)
sftp.close()

print('\n=== bridge 是否在跑 ===')
print(run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -match \'bridge\' } | Measure-Object).Count"'))
c.close()
