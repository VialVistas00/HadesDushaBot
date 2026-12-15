# -*- coding: utf-8 -*-
"""读虚拟机上的推理测试日志，只挑关键行。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)

sftp = c.open_sftp()
try:
    with sftp.open('D:/models/infer_test.log', 'r') as f:
        lines = f.read().decode('utf-8', 'replace').splitlines()
except Exception as e:
    print('读日志失败:', e)
    lines = []
sftp.close()

print('日志共 %d 行，关键内容：\n' % len(lines))
keep = []
for l in lines:
    s = l.strip()
    if (s.startswith('Q:') or s.startswith('A:') or 'tok/s' in s
            or s.startswith('load ') or 'Error' in s or 'Traceback' in s
            or 'peft' in s or 'bf16' in s):
        keep.append(s)
for l in keep[-40:]:
    print(' ', l[:200])

if not keep:
    print('（没匹配到，打印最后 20 行）')
    for l in lines[-20:]:
        print(' ', l[:200])
c.close()
