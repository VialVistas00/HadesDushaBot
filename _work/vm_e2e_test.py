# -*- coding: utf-8 -*-
"""端到端验证：用 console API 触发一轮，看本地模型是否真的在回复。"""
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


# 读 console token
sftp = c.open_sftp()
try:
    with sftp.open('/C:/qq-bridge/state/console-token', 'r') as f:
        tok = f.read().decode('utf-8', 'replace').strip()
except Exception as e:
    tok = ''
    print('读 token 失败:', e)
sftp.close()
print('console token:', (tok[:12] + '...') if tok else '(空)')

print('\n=== 1. 查 preset（验证 hades-qa 还在）===')
print(run('curl -s --max-time 10 -H "Authorization: Bearer %s" http://127.0.0.1:3100/api/presets 2>&1' % tok)[:700])

print('\n=== 2. 查模型目录（验证 local-hades 被 DSH 认了）===')
print(run('curl -s --max-time 15 -H "Authorization: Bearer %s" http://127.0.0.1:3100/api/models 2>&1' % tok)[:900])

print('\n=== 3. 触发一轮对话 ===')
print(run('curl -s --max-time 20 -X POST http://127.0.0.1:3100/api/socialV2/wake '
          '-H "Authorization: Bearer %s" -H "Content-Type: application/json" '
          '-d "{\\"key\\":\\"group:433850751\\",\\"reason\\":\\"admin\\"}" 2>&1' % tok)[:500])

print('\n=== 4. 等 60 秒看回复 ===')
time.sleep(60)
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 20"')[:2000])
c.close()
