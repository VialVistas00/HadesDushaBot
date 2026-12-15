# -*- coding: utf-8 -*-
"""确认 direct 变量的作用域能不能覆盖到普通聊天路径。"""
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

# 找 direct 定义 和 我插入的位置
print('=== direct 定义处 ===')
for i, l in enumerate(lines, 1):
    if 'const direct = isDirectAddress' in l:
        print('%5d | %s' % (i, l.strip()[:120]))

print('\n=== 我插入的位置 ===')
for i, l in enumerate(lines, 1):
    if 'askLocalHades(plainContent)' in l:
        print('%5d | %s' % (i, l.strip()[:120]))

# 打印 handleIncoming 到插入点之间的缩进结构（只看关键行）
print('\n=== handleIncoming 起点 ===')
start = None
for i, l in enumerate(lines, 1):
    if 'async function handleIncoming(kind, id, event, cfg)' in l:
        start = i
        print('%5d | %s' % (i, l.strip()[:120]))
        break

print('\n=== 插入点前后 12 行（看缩进层级）===')
ins = None
for i, l in enumerate(lines, 1):
    if 'askLocalHades(plainContent)' in l:
        ins = i
        break
if ins:
    for j in range(ins - 14, min(len(lines), ins + 10)):
        s = lines[j]
        indent = len(s) - len(s.lstrip())
        print('%5d | %s%s' % (j + 1, ' ' * min(indent, 10), s.strip()[:110]))
c.close()
