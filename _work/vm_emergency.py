# -*- coding: utf-8 -*-
"""紧急排查：消息到底断在哪一环。"""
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


print('=== 1. 服务端口全查 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":3080 :3100 :3000 :8090 :8137"'))

print('\n=== 2. bridge 日志最后 25 行（含最新时间戳）===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 25"')[:2500])

print('\n=== 3. 本地推理服务日志最后 10 行（有请求就会记）===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 10"')[:800])

print('\n=== 4. DSH 日志最后 12 行 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 12"')[:1200])
c.close()
