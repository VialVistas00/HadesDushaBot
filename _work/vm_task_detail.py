# -*- coding: utf-8 -*-
"""查每个 Hades 任务的触发器/上次运行，找出在弹窗的。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, HPORT, HUSER, HPASS = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'
VM_IP, VM_USER = '192.168.122.129', 'HPCT'
KEY = os.path.expanduser('~/.ssh/hades_kb_ed25519')


def connect():
    host = paramiko.SSHClient()
    host.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    host.connect(HOST, port=HPORT, username=HUSER, password=HPASS,
                 timeout=25, allow_agent=False, look_for_keys=False)
    chan = host.get_transport().open_channel(
        'direct-tcpip', (VM_IP, 22), ('127.0.0.1', 0), timeout=20)
    vm = paramiko.SSHClient()
    vm.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    vm.connect(VM_IP, port=22, username=VM_USER, sock=chan,
               key_filename=KEY, timeout=25, allow_agent=False, look_for_keys=False)
    return host, vm


host, vm = connect()


def vrun(cmd, t=120):
    _, o, e = vm.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


TASKS = ['HadesBridgeRestart', 'HadesBridgeStart', 'HadesConvert',
         'HadesDshRestart', 'HadesKB', 'HadesSvc', 'HadesTorchDl']

for tn in TASKS:
    print('\n' + '=' * 60)
    print('###', tn)
    # 用 csv 格式拿结构化字段，避免中文标签匹配问题
    out = vrun('schtasks /query /tn %s /fo CSV /v 2>nul' % tn, t=60)
    lines = [l for l in out.splitlines() if l.strip()]
    if len(lines) < 2:
        print('  (查询失败)')
        continue
    header = [h.strip('"') for h in lines[0].split('","')]
    vals = [v.strip('"') for v in lines[1].split('","')]
    want = ['TaskName', 'Next Run Time', 'Status', 'Last Run Time', 'Last Result',
            'Task To Run', 'Schedule Type', 'Start Time', 'Run As User', 'Scheduled Task State']
    for k in want:
        for i, h in enumerate(header):
            if h == k and i < len(vals):
                print('  %-22s %s' % (k, vals[i][:80]))
                break

vm.close()
host.close()
