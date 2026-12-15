# -*- coding: utf-8 -*-
"""抓出 bridge 日志里所有「AI 内部输出」，看真实回复内容。"""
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


log = run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 200"')

print('=== 所有 AI 输出 / 发送记录 ===')
for line in log.splitlines():
    s = line.strip()
    if any(k in s for k in ('AI 内部输出', '[send]', '工具已发送')):
        print(' ', s[:400])

print('\n\n=== 所有错误 ===')
found = False
for line in log.splitlines():
    s = line.strip()
    if any(k in s for k in ('出错', '失败', 'Stream', '500', 'Error')):
        print(' ', s[:250])
        found = True
if not found:
    print('  (无错误)')

print('\n\n=== 本地服务请求统计 ===')
reqs = run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\' | Select-Object -Last 15"')
for l in reqs.splitlines():
    if '[req]' in l:
        print(' ', l.strip()[:180])
c.close()
