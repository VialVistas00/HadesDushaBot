# -*- coding: utf-8 -*-
"""列出所有 Hades* 计划任务及其触发器，找出会弹窗的那几个。"""
import os, sys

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


print('=== 所有 Hades 相关任务 ===')
print(run('schtasks /query /fo LIST 2>nul | findstr /i "Hades"') or '(没有)')

print('\n=== 逐个看触发器和状态 ===')
for tn in ('HadesKB', 'HadesSvc', 'HadesBridgeStart', 'HadesBridgeRestart',
           'HadesDshRestart', 'HadesTorchDl', 'HadesConvert', 'HadesVenv'):
    out = run('schtasks /query /tn %s /fo LIST /v 2>nul' % tn, t=60)
    if not out or 'ERROR' in out.upper() or '错误' in out:
        print('  %-20s (不存在)' % tn)
        continue
    # 摘关键字段
    keep = {}
    for line in out.splitlines():
        for k in ('状态', 'Status', '下次运行时间', 'Next Run Time', '上次运行时间', 'Last Run Time',
                  '上次结果', 'Last Result', '要运行的任务', 'Task To Run', '计划类型', 'Schedule Type',
                  '开始时间', 'Start Time', '计划任务状态', 'Scheduled Task State'):
            if line.strip().startswith(k):
                keep[k] = line.split(':', 1)[-1].strip() if ':' in line else ''
    print('  --- %s ---' % tn)
    for k, v in keep.items():
        print('      %-14s %s' % (k, v[:90]))
c.close()
