# -*- coding: utf-8 -*-
"""查 config.json 现状：agentPreset 是不是被改回去了。"""
import json, os, sys, time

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
with sftp.open('/C:/qq-bridge/config.json', 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))

print('=== config.json 关键项 ===')
for k in ('agentPreset', 'workspaceTitle'):
    print('  %-16s %r' % (k, cfg.get(k)))
print('  slang.learnerPreset %r' % (cfg.get('slang', {}).get('learnerPreset')))
print('  dsh.provider        %r' % cfg['dsh'].get('provider'))
print('  dsh.model           %r' % cfg['dsh'].get('model'))
print('  dsh.authToken       %r' % ((cfg['dsh'].get('authToken') or '')[:14] + '...'))

# 找所有出现 qq-chat 的地方
raw = json.dumps(cfg, ensure_ascii=False)
print('\n=== 配置里所有 qq-chat 出现处 ===')
import re
for m in re.finditer(r'qq-chat', raw):
    s = max(0, m.start() - 60)
    print('  ...', raw[s:m.end() + 40].replace('\n', ' '), '...')

# 修改时间
print('\n=== 文件修改时间 ===')
print(run('powershell -NoProfile -Command "(Get-Item C:\\qq-bridge\\config.json).LastWriteTime"'))

# 是否有其它配置源
print('\n=== 别的配置文件 ===')
print(run('dir C:\\qq-bridge\\*.json 2>nul | findstr /i "config"'))
print(run('dir C:\\qq-bridge\\state\\*.json 2>nul | Select-Object -First 5'))
sftp.close()
c.close()
