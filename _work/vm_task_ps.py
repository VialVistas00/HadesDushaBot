# -*- coding: utf-8 -*-
"""用 Get-ScheduledTask 拿结构化信息（离可靠）。"""
import os, sys, json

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


PS = '''
$ErrorActionPreference = "SilentlyContinue"
$out = @()
Get-ScheduledTask | Where-Object { $_.TaskName -like "Hades*" } | ForEach-Object {
  $t = $_
  $info = $t | Get-ScheduledTaskInfo
  $trig = ($t.Triggers | ForEach-Object { $_.CimClass.CimClassName + "@" + $_.StartBoundary }) -join "; "
  $act  = ($t.Actions | ForEach-Object { $_.Execute + " " + $_.Arguments }) -join "; "
  $out += [PSCustomObject]@{
    Name      = $t.TaskName
    State     = $t.State
    LastRun   = $info.LastRunTime
    NextRun   = $info.NextRunTime
    LastCode  = $info.LastTaskResult
    Trigger   = $trig
    Action    = $act
  }
}
$out | ConvertTo-Json -Depth 4
'''
# 用 base64 传 PowerShell，避开引号地狱
import base64
enc = base64.b64encode(PS.encode('utf-16-le')).decode('ascii')
out = vrun('powershell -NoProfile -EncodedCommand %s' % enc, t=180)

try:
    data = json.loads(out)
    if isinstance(data, dict):
        data = [data]
    for t in data:
        print('\n' + '=' * 62)
        print('名称     ', t.get('Name'))
        print('状态     ', t.get('State'))
        print('上次运行 ', t.get('LastRun'))
        print('下次运行 ', t.get('NextRun'))
        print('上次结果 ', t.get('LastCode'))
        print('触发器   ', str(t.get('Trigger'))[:120])
        print('动作     ', str(t.get('Action'))[:120])
except Exception as e:
    print('解析失败:', e)
    print(out[:1500])

vm.close()
host.close()
