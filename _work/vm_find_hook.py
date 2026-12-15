# -*- coding: utf-8 -*-
"""找消息处理入口和唤醒点，确定前置路由该插在哪。"""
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

print('总行数:', len(lines))

print('\n=== 「计划唤醒」日志的位置 ===')
for i, l in enumerate(lines, 1):
    if '计划唤醒' in l:
        print('%5d | %s' % (i, l.strip()[:130]))

print('\n=== isDirectAddress 的调用点 ===')
for i, l in enumerate(lines, 1):
    if 'isDirectAddress(' in l and 'function isDirectAddress' not in l:
        print('%5d | %s' % (i, l.strip()[:130]))

print('\n=== 处理入站消息的函数（含 msg/event 的 function 定义）===')
for i, l in enumerate(lines, 1):
    s = l.strip()
    if (s.startswith('async function handle') or s.startswith('function handle')
            or 'onMessage' in s or 'handleGroupMessage' in s or 'handleIncoming' in s):
        print('%5d | %s' % (i, s[:130]))

print('\n=== 顶层 sendToQQ 定义 ===')
for i, l in enumerate(lines, 1):
    if 'async function sendToQQ' in l or 'function sendToQQ' in l:
        print('%5d | %s' % (i, l.strip()[:130]))
c.close()
