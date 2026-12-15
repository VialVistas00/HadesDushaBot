# -*- coding: utf-8 -*-
"""查「AI 内部输出（不自动转发）」的触发条件。"""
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


sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/src/bridge.js', 'r') as f:
    src = f.read().decode('utf-8', 'replace')
sftp.close()

lines = src.splitlines()
print('=== 「不自动转发」相关代码 ===')
hits = []
for i, l in enumerate(lines, 1):
    if '不自动转发' in l or 'AI 内部输出' in l:
        hits.append(i)

for h in hits:
    a = max(0, h - 25)
    b = min(len(lines), h + 12)
    print('\n--- 第 %d 行附近（%d-%d）---' % (h, a + 1, b))
    for i in range(a, b):
        mark = '>>' if i + 1 == h else '  '
        print('%s%5d | %s' % (mark, i + 1, lines[i].rstrip()[:135]))
c.close()
