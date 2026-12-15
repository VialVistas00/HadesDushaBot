# -*- coding: utf-8 -*-
"""最新日志：消息到底有没有进来，断在哪。"""
import os, sys, time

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


print('=== bridge 日志（最后 30 行，22:58 重启之后）===')
log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 30"')
print(log[:3000])

print('\n\n=== 本地服务日志（有没有收到请求）===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 15"')[:1500])

print('\n=== DSH 日志尾 15 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 15"')[:1500])
c.close()
