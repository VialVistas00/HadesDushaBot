# -*- coding: utf-8 -*-
"""抓 01:18 前后的完整日志，找真正的错误。"""
import os, sys, re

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


print('=== bridge 日志最后 40 行（原始）===')
log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 40"')
for l in log.splitlines():
    if l.strip():
        print(' ', l.rstrip()[:200])

print('\n\n=== 所有含「出错/失败/超时/Stream/Error」的行 ===')
for l in log.splitlines():
    if any(k in l for k in ('出错', '失败', '超时', 'Stream', 'Error', '错误', '异常')):
        print(' !', l.strip()[:220])

print('\n\n=== 本地服务日志（01:18 前后收到的请求）===')
svc = run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]|Traceback|Error\' | Select-Object -Last 10"')
for l in svc.splitlines():
    if l.strip():
        print(' ', l.strip()[:200])
c.close()
