# -*- coding: utf-8 -*-
"""读 12615-12685，找 else if(reserved2) 前面的条件。"""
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
print('=== 12615 - 12685 ===')
for i in range(12614, min(12685, len(lines))):
    print('%5d | %s' % (i + 1, lines[i].rstrip()[:135]))

print('\n\n=== 找 shouldAutoForward / canSend / 类似判定函数 ===')
for i, l in enumerate(lines, 1):
    if any(k in l for k in ('shouldAutoForward', 'autoForward', 'canAutoSend', 'shouldSend')):
        print('%5d | %s' % (i, l.strip()[:130]))
c.close()
