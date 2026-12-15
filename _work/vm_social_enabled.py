# -*- coding: utf-8 -*-
"""查 isSocialEnabled 的实现和 config 里 social/socialV2 的 enabled。"""
import json, os, sys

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


print('=== isSocialEnabled 实现 ===')
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/src/bridge.js', 'r') as f:
    src = f.read().decode('utf-8', 'replace')
sftp.close()
lines = src.splitlines()
for i, l in enumerate(lines, 1):
    if 'function isSocialEnabled' in l:
        for j in range(max(0, i - 3), min(len(lines), i + 12)):
            print('%5d | %s' % (j + 1, lines[j].rstrip()[:140]))
        break

print('\n=== config.json 里的 enabled 字段 ===')
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/config.json', 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))
sftp.close()
print('  social.enabled      =', cfg.get('social', {}).get('enabled'))
print('  socialV2.enabled    =', cfg.get('socialV2', {}).get('enabled'))
print('  social 键:', list(cfg.get('social', {}).keys())[:10])
print('  socialV2 键:', list(cfg.get('socialV2', {}).keys())[:10])

print('\n=== 角色状态（mode 可能是 silent）===')
sftp = c.open_sftp()
try:
    for p in ('/C:/qq-bridge/state/role.json', '/C:/qq-bridge/state/roles.json',
              '/C:/qq-bridge/state/social-v2.json', '/C:/qq-bridge/state/social.json'):
        try:
            with sftp.open(p, 'r') as f:
                txt = f.read().decode('utf-8', 'replace')
            print('  %s: %s' % (os.path.basename(p), txt[:300]))
        except Exception:
            pass
except Exception as e:
    print('  读失败', e)
sftp.close()

print('\n=== state 目录文件 ===')
print(run('dir C:\\qq-bridge\\state /b 2>nul'))
c.close()
