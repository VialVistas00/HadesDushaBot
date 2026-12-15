# -*- coding: utf-8 -*-
"""查历史对话：bridge 的会话摘要 + DSH 的 sessions。"""
import os, sys, json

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


print('=== bridge state 目录 ===')
print(run('dir C:\\qq-bridge\\state /b 2>nul')[:900])

print('\n=== DSH sessions 目录 ===')
print(run('dir C:\\Users\\HPCT\\.dsh\\sessions /b 2>nul')[:900])

print('\n=== DSH sessions 最近修改的 5 个 ===')
print(run('powershell -NoProfile -Command "Get-ChildItem C:\\Users\\HPCT\\.dsh\\sessions -Recurse -File -EA SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 5 | ForEach-Object { $_.LastWriteTime.ToString(\'MM-dd HH:mm\') + \'  \' + [math]::Round($_.Length/1KB,0) + \' KB  \' + $_.FullName.Replace(\'C:\\Users\\HPCT\\.dsh\\sessions\\\',\'\') }"'))

print('\n=== bridge 日志里的 agent 回复（最近 15 条）===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out | Select-String -Pattern \'agent 回复|AI 内部输出|本地模型\' | Select-Object -Last 15"')[:2500])
c.close()
