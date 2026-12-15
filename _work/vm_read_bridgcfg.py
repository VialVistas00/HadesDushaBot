# -*- coding: utf-8 -*-
"""读虚拟机 bridge.js 的模型配置段，并备份。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)

P = '/C:/qq-bridge/src/bridge.js'
sftp = c.open_sftp()

# 备份
STAMP = time.strftime('%Y%m%d-%H%M%S')
BAK = P + '.bak-before-local-' + STAMP
with sftp.open(P, 'r') as f:
    data = f.read()
with sftp.open(BAK, 'w') as f:
    f.write(data)
print('备份: %s (%.0f KB)' % (os.path.basename(BAK), len(data) / 1024))

# 读内容
with sftp.open(P, 'r') as f:
    content = f.read().decode('utf-8', 'replace')
sftp.close()

lines = content.splitlines()
print('总行数:', len(lines))

print('\n=== 690-780 行（模型配置区）===')
for i in range(689, min(780, len(lines))):
    print('%4d | %s' % (i + 1, lines[i].rstrip()[:150]))
c.close()
