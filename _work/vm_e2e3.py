# -*- coding: utf-8 -*-
"""端到端再测：触发一轮，看 500 是否消失、本地模型是否回复。"""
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
    ctok = f.read().decode('utf-8', 'replace').strip()
sftp.close()

# 记下当前日志行数
before = run('powershell -NoProfile -Command "(Get-Content C:\\qq-bridge\\logs\\bridge.out | Measure-Object -Line).Lines"')
print('日志起点行数:', before.strip())

print('\n=== 触发 ===')
print(run('curl -s --max-time 25 -X POST -H "x-console-token: %s" -H "Content-Type: application/json" '
          '-d "{\\"key\\":\\"group:433850751\\",\\"reason\\":\\"admin\\"}" '
          'http://127.0.0.1:3100/api/socialV2/wake' % ctok)[:300])

print('\n=== 观察 150 秒（只打新行）===')
seen = set()
for i in range(15):
    time.sleep(10)
    log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 10"')
    for l in log.splitlines():
        s = l.strip()
        if s and s not in seen:
            seen.add(s)
            if any(k in s for k in ('发送', '回复', '出错', '失败', '500', '错误', 'hades', 'local', 'Bot')):
                print('  [%3ds] %s' % ((i + 1) * 10, s[:160]))

print('\n=== 本地服务日志（看是否被调用）===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 12"')[:1200])
c.close()
