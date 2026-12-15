# -*- coding: utf-8 -*-
"""读 Start-NeroNet.ps1，确认它做什么，再决定怎么隐藏窗口。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, HPORT, HUSER, HPASS = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'
VM_IP, VM_USER = '192.168.122.129', 'HPCT'
KEY = os.path.expanduser('~/.ssh/hades_kb_ed25519')

host = paramiko.SSHClient()
host.set_missing_host_key_policy(paramiko.AutoAddPolicy())
host.connect(HOST, port=HPORT, username=HUSER, password=HPASS,
             timeout=25, allow_agent=False, look_for_keys=False)
chan = host.get_transport().open_channel('direct-tcpip', (VM_IP, 22), ('127.0.0.1', 0), timeout=20)
vm = paramiko.SSHClient()
vm.set_missing_host_key_policy(paramiko.AutoAddPolicy())
vm.connect(VM_IP, port=22, username=VM_USER, sock=chan,
           key_filename=KEY, timeout=25, allow_agent=False, look_for_keys=False)


def vrun(cmd, t=180):
    _, o, e = vm.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== Start-NeroNet.ps1 内容 ===')
sftp = vm.open_sftp()
try:
    with sftp.open('C:/NeroNet/scripts/Start-NeroNet.ps1', 'r') as f:
        content = f.read().decode('utf-8', 'replace')
    for i, l in enumerate(content.splitlines(), 1):
        print('%4d | %s' % (i, l.rstrip()[:130]))
except Exception as e:
    print('读失败:', e)
sftp.close()

print('\n=== NeroNet 目录结构 ===')
print(vrun('dir C:\\NeroNet\\scripts /b 2>nul')[:600])

print('\n=== 当前 NeroNet 进程 ===')
print(vrun('powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match \'NeroNet\' } | ForEach-Object { $_.ProcessId.ToString() + \'  \' + $_.Name + \'  \' + $_.CommandLine.Substring(0,[Math]::Min(80,$_.CommandLine.Length)) }"')[:1200])

vm.close()
host.close()
