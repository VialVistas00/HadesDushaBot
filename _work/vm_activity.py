# -*- coding: utf-8 -*-
"""读 qq-activity.log 看真实对话。"""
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


print('=== qq-activity.log 大小/时间 ===')
print(run('powershell -NoProfile -Command "$f=Get-Item C:\\qq-bridge\\state\\qq-activity.log; \'最后写入 \' + $f.LastWriteTime.ToString(\'MM-dd HH:mm\') + \'   \' + [math]::Round($f.Length/1KB,0) + \' KB\'"'))

print('\n=== 最后 40 行 ===')
log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\state\\qq-activity.log -Tail 40"')
for l in log.splitlines():
    if l.strip():
        print(' ', l.rstrip()[:240])
c.close()
