# -*- coding: utf-8 -*-
"""紧急回滚：把 bridge 切回 intern 云端模型，恢复 bot。"""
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


P = '/C:/qq-bridge/config.json'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))

print('=== 回滚前 ===')
print('  provider:', cfg['dsh'].get('provider'))
print('  model:   ', cfg['dsh'].get('model'))

cfg['dsh']['provider'] = 'intern'
cfg['dsh']['model'] = 'deepseek-v4.1-flash-1017'

with sftp.open(P, 'w') as f:
    f.write(json.dumps(cfg, ensure_ascii=False, indent=2).encode('utf-8'))
sftp.close()

print('\n=== 回滚后 ===')
print('  provider:', cfg['dsh']['provider'])
print('  model:   ', cfg['dsh']['model'])

print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')
print('\n=== 日志 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 10"')[:1000])
c.close()
