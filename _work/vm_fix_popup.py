# -*- coding: utf-8 -*-
"""修 NeroNet 弹窗：用 VBS 隐藏窗口包装 + 清理失效的 Hades* 任务。"""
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


# ── 1) 备份 NeroNet 任务定义（XML），出事能还原 ──
print('=== 备份 NeroNet 任务 XML ===')
xml = vrun('schtasks /query /tn NeroNet /xml 2>nul')
sftp = vm.open_sftp()
with sftp.open('C:/NeroNet/scripts/NeroNet.task.backup.xml', 'w') as f:
    f.write(xml.encode('utf-8'))
sftp.close()
print('  已存 C:\\NeroNet\\scripts\\NeroNet.task.backup.xml  (%d 字节)' % len(xml))

# ── 2) 写 VBS 包装器（窗口完全隐藏）──
print('\n=== 创建隐藏窗口包装器 ===')
VBS = ('Set sh = CreateObject("WScript.Shell")\r\n'
       'sh.Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -File ""C:\\NeroNet\\scripts\\Start-NeroNet.ps1""", 0, False\r\n')
sftp = vm.open_sftp()
with sftp.open('C:/NeroNet/scripts/run-hidden.vbs', 'w') as f:
    f.write(VBS.encode('utf-8'))
sftp.close()
print('  已写 C:\\NeroNet\\scripts\\run-hidden.vbs')

# ── 3) 改任务动作指向 VBS ──
print('\n=== 改任务动作 ===')
print(vrun('schtasks /change /tn NeroNet /tr "wscript.exe \\"C:\\NeroNet\\scripts\\run-hidden.vbs\\"" 2>&1', t=120))

print('\n=== 确认改动 ===')
PS = r'''
$t = Get-ScheduledTask -TaskName "NeroNet"
"动作: " + (($t.Actions | ForEach-Object { $_.Execute + " " + $_.Arguments }) -join ";")
"触发器数: " + $t.Triggers.Count
$i = $t | Get-ScheduledTaskInfo
"下次运行: " + $i.NextRunTime
'''
enc = base64.b64encode(PS.encode('utf-16-le')).decode('ascii')
print(vrun('powershell -NoProfile -EncodedCommand %s' % enc, t=180))

# ── 4) 清理已经失效的 Hades* 任务（都停在 11-27，不会触发但留着碍眼）──
print('\n=== 删除失效的 Hades* 任务 ===')
for tn in ('HadesBridgeRestart', 'HadesBridgeStart', 'HadesConvert',
           'HadesDshRestart', 'HadesTorchDl', 'HadesVenv'):
    r = vrun('schtasks /delete /tn %s /f 2>&1' % tn, t=60)
    ok = '成功' in r or 'SUCCESS' in r.upper()
    print('  %-22s %s' % (tn, '已删' if ok else r.strip()[:60]))

print('\n=== 保留的 Hades 任务（在用的）===')
print(vrun('schtasks /query /fo TABLE 2>nul | findstr /i "Hades"') or '(无)')

vm.close()
host.close()
