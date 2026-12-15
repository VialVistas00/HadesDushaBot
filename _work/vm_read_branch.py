# -*- coding: utf-8 -*-
"""读 handleIncoming 里 @我 之后的处理分支。"""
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

print('=== 12020 - 12105 ===')
for i in range(12019, min(12105, len(lines))):
    print('%5d | %s' % (i + 1, lines[i].rstrip()[:135]))
c.close()
