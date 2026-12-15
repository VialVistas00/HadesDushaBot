# -*- coding: utf-8 -*-
"""查 hades_kb (8137) 的 HTTP 接口格式，为预检索做准备。"""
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


print('=== 8137 服务信息 ===')
print(run('curl -s --max-time 8 http://127.0.0.1:8137/health 2>&1')[:300])
print(run('curl -s --max-time 8 http://127.0.0.1:8137/ 2>&1')[:300])

print('\n=== 试 /answer ===')
body = '{"q":"阿里阿德涅的纱线提升多少稀有度","k":5}'
print(run('curl -s --max-time 30 -X POST http://127.0.0.1:8137/answer '
          '-H "Content-Type: application/json" -d "%s" 2>&1' % body.replace('"', '\\"'))[:1200])

print('\n=== 试 /search ===')
print(run('curl -s --max-time 30 -X POST http://127.0.0.1:8137/search '
          '-H "Content-Type: application/json" -d "%s" 2>&1' % body.replace('"', '\\"'))[:1000])

print('\n=== hades_kb_server.py 的路由清单 ===')
print(run('powershell -NoProfile -Command "Select-String -Path D:\\hades-kb\\hades_kb_server.py -Pattern \'@app.(get|post)|def \' | Select-Object -First 25 | ForEach-Object { $_.LineNumber.ToString() + \': \' + $_.Line.Trim() }"')[:1500])
c.close()
