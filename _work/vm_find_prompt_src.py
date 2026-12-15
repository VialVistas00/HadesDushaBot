# -*- coding: utf-8 -*-
"""找「超过 120 分钟：默认不回」这段文字的来源。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)

sftp = c.open_sftp()

# 1) bridge.js 里找
with sftp.open('/C:/qq-bridge/src/bridge.js', 'r') as f:
    bsrc = f.read().decode('utf-8', 'replace')
print('=== bridge.js 里含「120 分钟」的行 ===')
for i, l in enumerate(bsrc.splitlines(), 1):
    if '120 分钟' in l or '120分钟' in l or 'qq_mark_re' in l:
        print('%5d | %s' % (i, l.strip()[:160]))

# 2) hades-qa preset 里找（DSH 的 persona / 规则）
sftp.close()
c2 = paramiko.SSHClient()
c2.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c2.connect('192.168.122.129', port=22, username='HPCT',
           key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
           timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=120):
    _, o, e = c2.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('\n=== DSH profile 里含「120 分钟」的行 ===')
print(run('powershell -NoProfile -Command "Select-String -Path C:\\Users\\HPCT\\.dsh\\profiles\\web\\cordis.patch.yml -Pattern \'120|mark_read|mark_re\' | Select-Object -First 10 | ForEach-Object { $_.LineNumber.ToString() + \': \' + $_.Line.Trim().Substring(0,[Math]::Min(130,$_.Line.Trim().Length)) }"')[:1500])

print('\n=== 请求转储（如果已有请求进来）===')
print(run('powershell -NoProfile -Command "if(Test-Path D:\\models\\req_dump.log){ Get-Content D:\\models\\req_dump.log -Tail 40 }else{\'(还没有请求)\'}"')[:2500])
c2.close()
