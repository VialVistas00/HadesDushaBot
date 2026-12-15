# -*- coding: utf-8 -*-
"""读发送判定条件（12560-12650）。"""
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
print('=== 12550 - 12650 ===')
for i in range(12549, min(12650, len(lines))):
    print('%5d | %s' % (i + 1, lines[i].rstrip()[:135]))
c.close()
