# -*- coding: utf-8 -*-
"""测 KB 接口（token=vmdev）。"""
import os, sys, urllib.parse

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
T = '&token=vmdev'

print('=== /answer ===')
print(run('curl -s --max-time 40 "http://127.0.0.1:8137/answer?q=%s&k=5%s" 2>&1' % (q, T), t=120)[:1500])

print('\n\n=== /search（看证据结构）===')
print(run('curl -s --max-time 40 "http://127.0.0.1:8137/search?q=%s&k=3%s" 2>&1' % (q, T), t=120)[:1200])

print('\n\n=== /code ===')
print(run('curl -s --max-time 40 "http://127.0.0.1:8137/code?q=%s&k=2%s" 2>&1' % (q, T), t=120)[:800])
c.close()
