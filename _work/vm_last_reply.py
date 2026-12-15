# -*- coding: utf-8 -*-
"""查 bot 最近的回复内容。"""
import os, sys, json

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


print('=== bridge 日志最后 20 行 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 20"')[:2200])

print('\n\n=== 本地服务日志（有 [req] 说明被调到）===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\' | Select-Object -Last 10"')[:1500] or '(没有请求记录)')

print('\n\n=== tool-calls 里最近的 qq_send_message ===')
print(run('dir C:\\qq-bridge\\state\\tool-calls.jsonl 2>nul') or '(没有 tool-calls.jsonl)')
r = run('powershell -NoProfile -Command "if(Test-Path C:\\qq-bridge\\state\\tool-calls.jsonl){ Get-Content C:\\qq-bridge\\state\\tool-calls.jsonl -Tail 5 }"')
print(r[:2500])
c.close()
