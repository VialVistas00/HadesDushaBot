# -*- coding: utf-8 -*-
"""在 bridge 源码里找 qq-chat 的硬编码位置。"""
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
print('=== bridge.js 里所有 qq-chat 出现处 ===')
for i, l in enumerate(lines, 1):
    if 'qq-chat' in l:
        print('%5d | %s' % (i, l.strip()[:140]))

print('\n=== 相关上下文（preset 解析函数附近）===')
for i, l in enumerate(lines, 1):
    if 'agentPreset' in l or 'resolvePreset' in l or 'presetFor' in l:
        print('%5d | %s' % (i, l.strip()[:140]))
c.close()
