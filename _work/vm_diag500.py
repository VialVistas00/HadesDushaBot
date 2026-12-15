# -*- coding: utf-8 -*-
"""查 500 的原因：DSH 侧和本地服务侧的日志。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== DSH 日志（尾 25 行）===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 25"')[:2200])

print('\n=== 本地推理服务日志（尾 20 行）===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 20"')[:1800])

print('\n=== 本地服务直接测（DSH 用的格式）===')
body = '{"model":"hades-dusa","messages":[{"role":"user","content":"测试"}],"max_tokens":30}'
print(run('curl -s --max-time 60 -X POST http://127.0.0.1:8090/v1/chat/completions '
          '-H "Content-Type: application/json" -H "Authorization: Bearer sk-local-hades" '
          '-d "%s" 2>&1' % body.replace('"', '\\"'))[:600])
c.close()
