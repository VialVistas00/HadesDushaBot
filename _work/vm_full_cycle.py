# -*- coding: utf-8 -*-
"""DSH 重启后：同步新 token -> 重启 bridge -> 触发一轮 -> 看结果。"""
import json, os, re, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=200):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


# 1) 抓新 token
log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 20"')
m = re.search(r'token=([A-Za-z0-9_\-]{20,})', log)
if not m:
    print('!! 抓不到新 token'); print(log[:500]); sys.exit(1)
tok = m.group(1)
print('新 DSH token:', tok[:12] + '...')

# 2) 更新 config
P = '/C:/qq-bridge/config.json'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))
old_tok = (cfg['dsh'].get('authToken') or '')[:12]
cfg['dsh']['authToken'] = tok
with sftp.open(P, 'w') as f:
    f.write(json.dumps(cfg, ensure_ascii=False, indent=2).encode('utf-8'))
sftp.close()
print('token: %s... -> %s...' % (old_tok, tok[:12]))

# 3) 重启 bridge
print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')

# 4) 触发
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/state/console-token', 'r') as f:
    ctok = f.read().decode('utf-8', 'replace').strip()
sftp.close()

print('\n=== 触发一轮 ===')
print(run('curl -s --max-time 25 -X POST -H "x-console-token: %s" -H "Content-Type: application/json" '
          '-d "{\\"key\\":\\"group:433850751\\",\\"reason\\":\\"admin\\"}" '
          'http://127.0.0.1:3100/api/socialV2/wake' % ctok)[:300])

print('\n=== 观察 120 秒 ===')
seen = set()
for i in range(12):
    time.sleep(10)
    log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 8"')
    for l in log.splitlines():
        s = l.strip()
        if s and s not in seen and any(k in s for k in
                                       ('发送', '回复', '错误', '失败', '出错', 'hades-dusa', 'local', 'API')):
            seen.add(s)
            print('  [%3ds] %s' % ((i + 1) * 10, s[:150]))
c.close()
