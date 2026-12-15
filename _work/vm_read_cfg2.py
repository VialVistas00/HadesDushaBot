# -*- coding: utf-8 -*-
"""看 agent-default-model 完整内容，以及 hades-qa preset 能否单独指定模型。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)

P = '/C:/Users/HPCT/.dsh/profiles/web/cordis.patch.yml'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    content = f.read().decode('utf-8', 'replace')
sftp.close()

lines = content.splitlines()
print('=== agent-default-model 完整（470 到结尾）===')
for i in range(469, len(lines)):
    print('%4d | %s' % (i + 1, lines[i].rstrip()[:150]))

print('\n=== hades-qa preset 起始位置 ===')
for i, l in enumerate(lines, 1):
    if 'hades-qa' in l or 'agent-preset' in l:
        print('%4d | %s' % (i, l.rstrip()[:130]))

print('\n=== preset 段里有没有 model 相关 ===')
in_hades = False
for i, l in enumerate(lines, 1):
    if 'hades-qa' in l:
        in_hades = True
        start = i
    if in_hades and i > start and l and not l.startswith(' ') and l.startswith('- '):
        in_hades = False
    if in_hades:
        low = l.lower()
        if any(k in low for k in ('model', 'provider', 'llm', 'temperature', 'max_tokens')):
            print('%4d | %s' % (i, l.rstrip()[:130]))

print('\n=== 文件末尾 10 行 ===')
for i in range(max(0, len(lines) - 10), len(lines)):
    print('%4d | %s' % (i + 1, lines[i].rstrip()[:150]))
c.close()
