# -*- coding: utf-8 -*-
"""用正确的 header（x-console-token）验证并触发一轮。"""
import os, sys, time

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


sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/state/console-token', 'r') as f:
    tok = f.read().decode('utf-8', 'replace').strip()
sftp.close()
print('token:', tok[:14] + '...')

H = '-H "x-console-token: %s"' % tok

print('\n=== 1. preset 列表（确认 hades-qa 还在）===')
print(run('curl -s --max-time 12 %s http://127.0.0.1:3100/api/presets' % H)[:800])

print('\n=== 2. 模型目录（确认 local-hades 被认）===')
print(run('curl -s --max-time 20 %s http://127.0.0.1:3100/api/models' % H)[:1200])

print('\n=== 3. 触发一轮 group:433850751 ===')
print(run('curl -s --max-time 25 -X POST %s -H "Content-Type: application/json" '
          '-d "{\\"key\\":\\"group:433850751\\",\\"reason\\":\\"admin\\"}" '
          'http://127.0.0.1:3100/api/socialV2/wake' % H)[:500])

print('\n=== 4. 等 90 秒，看是否有回复 ===')
for i in range(9):
    time.sleep(10)
    log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 6"')
    new = [l for l in log.splitlines() if any(k in l for k in ('发送', '回复', '错误', '失败', 'preset', 'hades-dusa', 'local'))]
    if new:
        print('  [%3ds] %s' % ((i + 1) * 10, new[-1][:130]))
c.close()
