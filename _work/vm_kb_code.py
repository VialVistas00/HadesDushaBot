# -*- coding: utf-8 -*-
"""测 /code（拿 Lua 源码块）和 /batch。"""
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


T = '&token=vmdev'
print('=== /code?ident=TemporaryBoonRarityTrait&game=hades1 ===')
print(run('curl -s --max-time 40 "http://127.0.0.1:8137/code?ident=TemporaryBoonRarityTrait&game=hades1&limit=3%s" 2>&1' % T, t=120)[:1600])

print('\n\n=== /entry?ident=... ===')
print(run('curl -s --max-time 40 "http://127.0.0.1:8137/entry?ident=TemporaryBoonRarityTrait%s" 2>&1' % T, t=120)[:800])

print('\n\n=== /stats ===')
print(run('curl -s --max-time 20 "http://127.0.0.1:8137/stats%s" 2>&1' % T, t=60)[:500])

print('\n\n=== do_code 的实现（本地源码）===')
print(run('powershell -NoProfile -Command "Get-Content D:\\hades-kb\\hades_kb_server.py | Select-Object -Skip 127 -First 20"')[:1200])
c.close()
