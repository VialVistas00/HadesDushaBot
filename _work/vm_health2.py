# -*- coding: utf-8 -*-
"""补查：provider 配置、bridge 最近活动、本地模型是否被调用过。"""
import json, os, sys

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


print('=== provider 配置 ===')
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/config.json', 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))
sftp.close()
print('  provider :', cfg['dsh'].get('provider'))
print('  model    :', cfg['dsh'].get('model'))
print('  preset   :', cfg.get('agentPreset'))
print('  socialV2.agentPreset:', cfg.get('socialV2', {}).get('agentPreset'))

print('\n=== bridge 日志文件 ===')
print(run('powershell -NoProfile -Command "$f=Get-Item C:\\qq-bridge\\logs\\bridge.out; \'最后写入: \' + $f.LastWriteTime.ToString(\'MM-dd HH:mm:ss\') + \'   大小 \' + [math]::Round($f.Length/1KB,0) + \' KB\'"'))

print('\n=== bridge 日志最后 12 行 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 12"')[:1400])

print('\n=== 本地模型被调用过吗（[req] 记录）===')
r = run('powershell -NoProfile -Command "(Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\').Count"')
print('  累计请求数:', r.strip())
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\' | Select-Object -Last 5"'))

print('\n=== 前置路由是否触发过（本地模型命中/回退）===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out | Select-String -Pattern \'本地模型\' | Select-Object -Last 8"') or '  (还没有触发过)')

print('\n=== 服务运行时长 ===')
print(run('powershell -NoProfile -Command "Get-Process python,node -EA SilentlyContinue | Where-Object { $_.Id -in 81160,91292,162612,71464 } | ForEach-Object { $_.Id.ToString() + \'  \' + $_.ProcessName + \'  启动 \' + $_.StartTime.ToString(\'MM-dd HH:mm\') }"'))
c.close()
