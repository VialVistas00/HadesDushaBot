# -*- coding: utf-8 -*-
"""查 DSH web (3080) 为何没起，以及 bridge 状态。"""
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


print('=== dshweb 日志尾部 ===')
print(run('powershell -NoProfile -Command "if(Test-Path C:\\qq-bridge\\logs\\dshweb.out){ Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 15 }else{\'(无日志)\'}"')[:1500])

print('\n=== bridge 日志尾部 ===')
print(run('powershell -NoProfile -Command "if(Test-Path C:\\qq-bridge\\logs\\bridge.out){ Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 12 }else{ Get-ChildItem C:\\qq-bridge\\logs | Select-Object -First 6 -ExpandProperty Name }"')[:1200])

print('\n=== 全部监听端口 ===')
print(run('netstat -ano | findstr LISTENING | findstr "127.0.0.1"')[:900])
c.close()
