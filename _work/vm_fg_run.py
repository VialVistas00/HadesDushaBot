# -*- coding: utf-8 -*-
"""前台跑服务抓错误。"""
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


print('=== 检查 re 是否导入 ===')
print(run('powershell -NoProfile -Command "Select-String -Path D:\\models\\hades_service.py -Pattern \'^import|^from\' | Select-Object -First 8 | ForEach-Object { $_.LineNumber.ToString() + \': \' + $_.Line }"'))

print('\n=== 前台跑 20 秒 ===')
out = run('C:\\Users\\HPCT\\tools\\python\\python.exe D:\\models\\hades_service.py 2>&1', t=25)
# 只看关键行
for l in out.splitlines():
    if any(k in l for k in ('Traceback', 'Error', 'error', 'raise', 'line ', 'File ', 'NameError', 'ready', 'loading', 'mine')):
        print(' ', l[:200])
c.close()
