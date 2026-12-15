# -*- coding: utf-8 -*-
"""第三次端到端测试：上下文已限制，看能否正常回复。"""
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

# 记录基线行数
base = int(run('powershell -NoProfile -Command "(Get-Content C:\\qq-bridge\\logs\\bridge.out | Measure-Object -Line).Lines"').strip() or 0)
print('日志基线行数:', base)

print('\n=== 触发 ===')
print(run('curl -s --max-time 25 -X POST -H "x-console-token: %s" -H "Content-Type: application/json" '
          '-d "{\\"key\\":\\"group:433850751\\",\\"reason\\":\\"admin\\"}" '
          'http://127.0.0.1:3100/api/socialV2/wake' % ctok)[:250])

print('\n=== 观察 180 秒 ===')
for i in range(18):
    time.sleep(10)
    # 只取基线之后的新行
    new = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out | Select-Object -Skip %d" ' % base)
    if new.strip():
        for l in new.splitlines():
            s = l.strip()
            if s and any(k in s for k in ('发送', '回复', '出错', '失败', '500', '错误', 'Bot', 'msg')):
                print('  [%3ds] %s' % ((i + 1) * 10, s[:170]))
                base += 1

print('\n=== 本地服务日志 ===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 8"')[:900])
c.close()
