# -*- coding: utf-8 -*-
"""验证 bot 链路：bridge 是否健康、preset 是否挂上、能否触发一轮。"""
import json, os, sys, time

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


print('=== 1. 服务端口 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":3080 :3100 :3000 :8137 :8090"'))

print('\n=== 2. DSH 可用 preset（关键）===')
sftp = c.open_sftp()
try:
    with sftp.open('/C:/qq-bridge/state/console-token', 'r') as f:
        tok = f.read().decode('utf-8', 'replace').strip()
    print('  console token 读到，长度', len(tok))
except Exception as e:
    tok = ''
    print('  读 token 失败:', e)
sftp.close()

if tok:
    print(run('curl -s --max-time 10 -H "Authorization: Bearer %s" http://127.0.0.1:3100/api/presets 2>&1' % tok)[:600])

print('\n=== 3. bridge 日志最新 8 行 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 8"')[:1200])

print('\n=== 4. 本地推理服务健康 ===')
print(run('curl -s --max-time 5 http://127.0.0.1:8090/health'))
c.close()
