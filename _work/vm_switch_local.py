# -*- coding: utf-8 -*-
"""更新 bridge config：新 token + 切到本地模型；然后重启 bridge。"""
import json, os, re, sys, time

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


# 1) 从 DSH 日志抓新 token
log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 30"')
m = re.search(r'token=([A-Za-z0-9_\-]{20,})', log)
if not m:
    print('!! 抓不到 token，日志：')
    print(log[:600])
    sys.exit(1)
NEWTOK = m.group(1)
print('新 DSH token:', NEWTOK[:12] + '...')

# 2) 改 config.json
P = '/C:/qq-bridge/config.json'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))

print('\n=== 改前 ===')
print('  provider:', cfg['dsh'].get('provider'))
print('  model:   ', cfg['dsh'].get('model'))
print('  token:   ', (cfg['dsh'].get('authToken') or '')[:12] + '...')

cfg['dsh']['authToken'] = NEWTOK
cfg['dsh']['provider'] = 'local-hades'
cfg['dsh']['model'] = 'hades-dusa'

with sftp.open(P, 'w') as f:
    f.write(json.dumps(cfg, ensure_ascii=False, indent=2).encode('utf-8'))
sftp.close()

print('\n=== 改后 ===')
print('  provider:', cfg['dsh']['provider'])
print('  model:   ', cfg['dsh']['model'])

# 3) 重启 bridge
print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    print('  kill', pid, run('taskkill /F /PID %s /T 2>&1' % pid, t=60)[:60])
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(25)

print('\n=== bridge 状态 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')
print('\n=== 新日志 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 14"')[:1500])
c.close()
