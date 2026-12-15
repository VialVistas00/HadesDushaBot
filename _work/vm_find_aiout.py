# -*- coding: utf-8 -*-
"""定位「AI 内部输出」日志的确切代码位置。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)

sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/src/bridge.js', 'r') as f:
    src = f.read().decode('utf-8', 'replace')
sftp.close()

lines = src.splitlines()
print('=== 含「AI 内部输出」的行 ===')
for i, l in enumerate(lines, 1):
    if 'AI 内部输出' in l:
        print('%5d | %s' % (i, l.strip()[:150]))

print('\n=== 该行前后 30 行 ===')
for i, l in enumerate(lines, 1):
    if 'AI 内部输出' in l:
        a, b = max(0, i - 32), min(len(lines), i + 8)
        for j in range(a, b):
            mark = '>>' if j + 1 == i else '  '
            print('%s%5d | %s' % (mark, j + 1, lines[j].rstrip()[:132]))
        break
c.close()
