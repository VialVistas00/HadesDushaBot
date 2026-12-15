# -*- coding: utf-8 -*-
"""切回 local-hades，重启 bridge，验证真实链路。"""
import json, os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


P = '/C:/qq-bridge/config.json'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))

cfg['dsh']['provider'] = 'local-hades'
cfg['dsh']['model'] = 'hades-dusa'
with sftp.open(P, 'w') as f:
    f.write(json.dumps(cfg, ensure_ascii=False, indent=2).encode('utf-8'))
sftp.close()
print('已切到 local-hades / hades-dusa')

print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')

print('\n=== 触发一轮（走真实链路）===')
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/state/console-token', 'r') as f:
    ctok = f.read().decode('utf-8', 'replace').strip()
sftp.close()

print(run('curl -s --max-time 25 -X POST -H "x-console-token: %s" -H "Content-Type: application/json" '
          '-d "{\\"key\\":\\"group:433850751\\",\\"reason\\":\\"admin\\"}" '
          'http://127.0.0.1:3100/api/socialV2/wake' % ctok)[:250])

print('\n=== 观察 120 秒 ===')
seen = set()
for i in range(12):
    time.sleep(10)
    log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 8"')
    for l in log.splitlines():
        s = l.strip()
        if s and s not in seen and any(k in s for k in
                                       ('发送', '出错', '失败', 'Stream', '500', 'hades-dusa', 'local')):
            seen.add(s)
            print('  [%3ds] %s' % ((i + 1) * 10, s[:150]))
c.close()
