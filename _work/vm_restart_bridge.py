# -*- coding: utf-8 -*-
"""重启 bridge（用 schtasks 脱离 SSH 会话），让新 config 生效。"""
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


BAT = r'''@echo off
chcp 65001 >nul 2>&1
echo ==== restart %DATE% %TIME% ==== >> C:\qq-bridge\logs\bridge.out
taskkill /F /PID 29012 /T >nul 2>&1
timeout /t 2 >nul
cd /d C:\qq-bridge
set NODE_PATH=C:\qq-bridge\node_modules
start "" /b "C:\Program Files\nodejs\node.exe" src\bridge.js >> C:\qq-bridge\logs\bridge.out 2>&1
timeout /t 8 >nul
powerShell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"name='node.exe'\" | Where-Object { $_.CommandLine -like '*src\bridge.js*' } | ForEach-Object { 'NEWBRIDGE_PID=' + $_.ProcessId }" >> C:\qq-bridge\logs\bridge.out 2>&1
'''

sftp = c.open_sftp()
with sftp.open('C:/Users/HPCT/restart_bridge.bat', 'w') as f:
    f.write(BAT)
sftp.close()
print('restart_bridge.bat 已写')

print('\n=== 提交计划任务 ===')
run('schtasks /delete /tn HadesBridgeRestart /f 2>nul', t=60)
run('schtasks /create /tn HadesBridgeRestart /tr "C:\\Users\\HPCT\\restart_bridge.bat" /sc once /st 23:56 /f', t=60)
print('  ', run('schtasks /run /tn HadesBridgeRestart 2>&1', t=60))

print('\n=== 等 20 秒 ===')
time.sleep(20)

print('=== 端口 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":3100 :3000"'))

print('\n=== bridge 日志尾部 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 12"')[:1400])
c.close()
