# -*- coding: utf-8 -*-
"""备份 DSH 配置，并找出模型 provider 的配置位置。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


STAMP = time.strftime('%Y%m%d-%H%M%S')
P = 'C:/Users/HPCT/.dsh/profiles/web/cordis.patch.yml'

print('=== 1. 备份 ===')
print(run('copy "%s" "%s.bak-before-local-llm-%s" 2>&1' % (P, P, STAMP)))
print(run('dir C:\\Users\\HPCT\\.dsh\\profiles\\web\\*.bak-before-local* 2>nul'))

print('\n=== 2. 文件大小与行数 ===')
print(run('powershell -NoProfile -Command "$f=\'%s\'; \'lines: \' + (Get-Content $f).Count + \'  bytes: \' + (Get-Item $f).Length"' % P))

# 用 sftp 读内容分析
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    content = f.read().decode('utf-8', 'replace')
sftp.close()

lines = content.splitlines()
print('\n=== 3. 含 model / provider / deepseek 的行 ===')
for i, l in enumerate(lines, 1):
    low = l.lower()
    if any(k in low for k in ('model', 'provider', 'deepseek', 'api_base', 'baseurl', 'base_url', 'endpoint')):
        print('%4d | %s' % (i, l.rstrip()[:130]))

print('\n=== 4. 顶层结构（缩进 <=2 的键）===')
for i, l in enumerate(lines, 1):
    if l.strip() and not l.startswith(' ') and not l.startswith('#'):
        print('%4d | %s' % (i, l.rstrip()[:110]))
c.close()
