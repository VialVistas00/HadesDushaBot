# -*- coding: utf-8 -*-
"""查 NeroNet 任务的详细触发器，并清理已失效的 Hades* 任务。"""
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
$t = Get-ScheduledTask -TaskName "NeroNet"
"任务名   : " + $t.TaskName
"路径     : " + $t.TaskPath
"状态     : " + $t.State
"作者     : " + $t.Author
"描述     : " + $t.Description
""
"--- 动作 ---"
$t.Actions | ForEach-Object { "  " + $_.Execute + "  " + $_.Arguments }
""
"--- 触发器 ---"
$i = 0
$t.Triggers | ForEach-Object {
  $i++
  "  [$i] " + $_.CimClass.CimClassName
  "      StartBoundary : " + $_.StartBoundary
  "      Enabled       : " + $_.Enabled
  if ($_.Repetition) {
    "      Repetition    : 间隔 " + $_.Repetition.Interval + "  持续 " + $_.Repetition.Duration
  }
  if ($_.CimClass.CimClassName -eq "MSFT_TaskTimeTrigger") {
    "      RandomDelay   : " + $_.RandomDelay
  }
}
""
"--- 设置 ---"
"  Hidden            : " + $t.Settings.Hidden
"  DisallowStartIfOnBatteries : " + $t.Settings.DisallowStartIfOnBatteries
"  ExecutionTimeLimit : " + $t.Settings.ExecutionTimeLimit
'''
enc = base64.b64encode(PS.encode('utf-16-le')).decode('ascii')
print(vrun('powershell -NoProfile -EncodedCommand %s' % enc, t=180))
vm.close()
host.close()
