# -*- coding: utf-8 -*-
"""查两个 hades_service 进程的来历，找出重复启动的源头。"""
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


print('=== 两个进程的详情 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { \'pid=\' + $_.ProcessId + \'  父=\' + $_.ParentProcessId + \'  创建=\' + $_.CreationDate + \'  cmd=\' + $_.CommandLine }"'))

print('\n=== 启动脚本内容 ===')
print(run('type C:\\Users\\HPCT\\start_hades_svc.bat'))

print('\n=== 计划任务状态 ===')
print(run('schtasks /query /tn HadesSvc /fo LIST 2>nul | findstr /i "Status Next Last Result"'))

print('\n=== 是否有别的计划任务也启动它 ===')
print(run('schtasks /query /fo LIST 2>nul | findstr /i "hades"'))

print('\n=== bridge 最近处理了什么（01:18 那次）===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 30 | Select-String -Pattern \'01:1|01:2|出错|失败|发送\'"')[:1800])
c.close()
