# -*- coding: utf-8 -*-
"""列出所有「有下次运行时间」的任务，找真正在弹窗的那个。"""
import os, sys, base64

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


def vrun(cmd, t=240):
    _, o, e = vm.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


PS = r'''
$ErrorActionPreference = "SilentlyContinue"
$rows = @()
Get-ScheduledTask | ForEach-Object {
  $info = $_ | Get-ScheduledTaskInfo
  if ($info.NextRunTime -ne $null) {
    $act = ($_.Actions | ForEach-Object { $_.Execute }) -join ";"
    $trg = ($_.Triggers | ForEach-Object { $_.CimClass.CimClassName }) -join ";"
    $rows += ($_.TaskPath + $_.TaskName) + "|" + $_.State + "|" + $info.NextRunTime.ToString("MM-dd HH:mm") + "|" + $trg + "|" + $act
  }
}
if ($rows.Count -eq 0) { "NONE" } else { $rows -join "`n" }
'''
enc = base64.b64encode(PS.encode('utf-16-le')).decode('ascii')
out = vrun('powershell -NoProfile -EncodedCommand %s' % enc, t=240)

print('=== 有下次运行时间的任务 ===')
if out.strip() == 'NONE':
    print('  (一个都没有)')
else:
    for line in out.splitlines():
        parts = line.split('|')
        if len(parts) >= 5:
            print('\n  任务  ', parts[0])
            print('  状态  ', parts[1])
            print('  下次  ', parts[2])
            print('  触发器', parts[3][:100])
            print('  动作  ', parts[4][:100])

print('\n\n=== 所有 Hades* 的完整状态（含禁用/就绪）===')
PS2 = r'''
$ErrorActionPreference = "SilentlyContinue"
Get-ScheduledTask | Where-Object { $_.TaskName -like "Hades*" } | ForEach-Object {
  $i = $_ | Get-ScheduledTaskInfo
  $_.TaskName + "  state=" + $_.State + "  next=" + $i.NextRunTime + "  last=" + $i.LastRunTime.ToString("MM-dd HH:mm")
}
'''
enc2 = base64.b64encode(PS2.encode('utf-16-le')).decode('ascii')
print(vrun('powershell -NoProfile -EncodedCommand %s' % enc2, t=180))

vm.close()
host.close()
