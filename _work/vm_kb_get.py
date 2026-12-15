# -*- coding: utf-8 -*-
"""测 8137 的 GET 接口返回格式。"""
import os, sys, json, urllib.parse, urllib.request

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


q = urllib.parse.quote('阿里阿德涅的纱线提升多少稀有度')
print('=== /answer ===')
r = run('curl -s --max-time 40 "http://127.0.0.1:8137/answer?q=%s&k=5" 2>&1' % q, t=120)
print(r[:1800])

print('\n\n=== /search ===')
r2 = run('curl -s --max-time 40 "http://127.0.0.1:8137/search?q=%s&k=3" 2>&1' % q, t=120)
print(r2[:1000])

print('\n\n=== /code（可能能拿到源码块）===')
r3 = run('curl -s --max-time 40 "http://127.0.0.1:8137/code?q=%s&k=3" 2>&1' % q, t=120)
print(r3[:800])
c.close()
