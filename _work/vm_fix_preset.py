# -*- coding: utf-8 -*-
"""修 bridge 的 preset 配置（qq-chat -> hades-qa），让 bot 先能用。
顺带把 dsh 的 provider/model 做成可切换（先不切，只留开关）。
"""
import json, os, sys, time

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


P = '/C:/qq-bridge/config.json'
sftp = c.open_sftp()

# 备份
STAMP = time.strftime('%Y%m%d-%H%M%S')
with sftp.open(P, 'r') as f:
    raw = f.read()
with sftp.open(P + '.bak-' + STAMP, 'w') as f:
    f.write(raw)
print('备份 config.json (%d bytes)' % len(raw))

cfg = json.loads(raw.decode('utf-8', 'replace'))
print('\n=== 修改前 ===')
print('  agentPreset:', cfg.get('agentPreset'))
print('  dsh:', json.dumps(cfg.get('dsh', {}), ensure_ascii=False))

# 修 preset
cfg['agentPreset'] = 'hades-qa'
# 顺带修黑话学习的 preset
if isinstance(cfg.get('slang'), dict):
    cfg['slang']['learnerPreset'] = 'hades-qa'
    print('  slang.learnerPreset → hades-qa')

print('\n=== 修改后 ===')
print('  agentPreset:', cfg.get('agentPreset'))

with sftp.open(P, 'w') as f:
    f.write(json.dumps(cfg, ensure_ascii=False, indent=2).encode('utf-8'))
sftp.close()
print('\n已写入')

# 验证 JSON 合法
print('\n=== 校验 ===')
print(run('powershell -NoProfile -Command "try { $j = Get-Content C:\\qq-bridge\\config.json -Raw | ConvertFrom-Json; \'JSON OK, agentPreset=\' + $j.agentPreset } catch { \'JSON BAD: \' + $_.Exception.Message }"'))
c.close()
