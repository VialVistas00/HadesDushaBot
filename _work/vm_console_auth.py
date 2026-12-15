# -*- coding: utf-8 -*-
"""查 bridge console 的认证方式，以及 config 里的 consoleToken 现状。"""
import json, os, sys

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


print('=== config.json 的 console 相关 ===')
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/config.json', 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))
for k in ('consolePort', 'consoleToken', 'agentPreset'):
    print('  %-14s %r' % (k, cfg.get(k)))
print('  dsh.provider  ', cfg['dsh'].get('provider'))
print('  dsh.model     ', cfg['dsh'].get('model'))

print('\n=== state/console-token 文件 ===')
try:
    with sftp.open('/C:/qq-bridge/state/console-token', 'r') as f:
        print('  ', f.read().decode('utf-8', 'replace').strip()[:48])
except Exception as e:
    print('  读失败:', e)
sftp.close()

print('\n=== bridge.js 里的 console 鉴权逻辑 ===')
print(run('powershell -NoProfile -Command "Select-String -Path C:\\qq-bridge\\src\\bridge.js -Pattern \'consoleToken|未授权|x-console\' | Select-Object -First 12 | ForEach-Object { $_.LineNumber.ToString() + \': \' + $_.Line.Trim().Substring(0,[Math]::Min(110,$_.Line.Trim().Length)) }"')[:1500])
c.close()
