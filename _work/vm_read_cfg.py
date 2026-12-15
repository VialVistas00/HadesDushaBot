# -*- coding: utf-8 -*-
"""用 sftp 安全备份，并读出 provider 与 agent-default-model 的完整结构。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)

P = '/C:/Users/HPCT/.dsh/profiles/web/cordis.patch.yml'
sftp = c.open_sftp()

# ── 备份（sftp 复制，最可靠）──
STAMP = time.strftime('%Y%m%d-%H%M%S')
BAK = P + '.bak-before-local-' + STAMP
with sftp.open(P, 'r') as f:
    data = f.read()
with sftp.open(BAK, 'w') as f:
    f.write(data)
print('备份完成: %s  (%d bytes)' % (os.path.basename(BAK), len(data)))

with sftp.open(P, 'r') as f:
    content = f.read().decode('utf-8', 'replace')
sftp.close()

lines = content.splitlines()
print('总行数:', len(lines))


def show(a, b, title):
    print('\n=== %s（第 %d-%d 行）===' % (title, a, b))
    for i in range(a - 1, min(b, len(lines))):
        print('%4d | %s' % (i + 1, lines[i].rstrip()[:140]))


show(25, 100, 'LLM providers 配置')
show(465, min(500, len(lines)), 'agent-default-model')
c.close()
