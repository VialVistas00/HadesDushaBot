# -*- coding: utf-8 -*-
"""修 socialV2.agentPreset（reserved2 模式实际用的就是这个）。"""
import json, os, sys, re, time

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


P = '/C:/qq-bridge/config.json'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    raw = f.read().decode('utf-8', 'replace')
cfg = json.loads(raw)

print('=== 当前 socialV2 段 ===')
sv2 = cfg.get('socialV2', {})
print('  agentPreset:', repr(sv2.get('agentPreset')))
print('  enabled:    ', repr(sv2.get('enabled')))
print('  socialV2 全部键:', list(sv2.keys())[:12])

# 修
changed = []
if sv2.get('agentPreset') != 'hades-qa':
    cfg.setdefault('socialV2', {})['agentPreset'] = 'hades-qa'
    changed.append('socialV2.agentPreset -> hades-qa')

if cfg.get('slang', {}).get('learnerPreset') in (None, '', 'qq-chat', 'qq-chat-v2'):
    cfg.setdefault('slang', {})['learnerPreset'] = 'hades-qa'
    changed.append('slang.learnerPreset -> hades-qa')

if cfg.get('agentPreset') != 'hades-qa':
    cfg['agentPreset'] = 'hades-qa'
    changed.append('agentPreset -> hades-qa')

if changed:
    STAMP = time.strftime('%Y%m%d-%H%M%S')
    with sftp.open(P + '.bak4-' + STAMP, 'w') as f:
        f.write(raw.encode('utf-8'))
    with sftp.open(P, 'w') as f:
        f.write(json.dumps(cfg, ensure_ascii=False, indent=2).encode('utf-8'))
    print('\n已修改：')
    for x in changed:
        print('  -', x)
    print('  备份 bak4-%s' % STAMP)
else:
    print('\n无需修改')

print('\n=== 改后再看 ===')
with sftp.open(P, 'r') as f:
    cfg2 = json.loads(f.read().decode('utf-8', 'replace'))
print('  agentPreset:', cfg2.get('agentPreset'))
print('  socialV2.agentPreset:', cfg2.get('socialV2', {}).get('agentPreset'))
print('  slang.learnerPreset:', cfg2.get('slang', {}).get('learnerPreset'))
print('  dsh.provider/model:', cfg2['dsh'].get('provider'), '/', cfg2['dsh'].get('model'))
sftp.close()

print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(20)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')
print('\n=== 新日志 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 8"')[:900])
c.close()
