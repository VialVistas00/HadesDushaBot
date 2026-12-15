# -*- coding: utf-8 -*-
"""全面检查：机器人链路 + 本地模型服务的在线情况。"""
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


print('=== 1. 端口监听 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":8090 :3080 :3100 :3000 :3001 :8137"'))

print('\n=== 2. 各服务健康 ===')
print('  本地推理 8090:', run('curl -s --max-time 6 http://127.0.0.1:8090/health') or '(无响应)')
print('  KB     8137 :', run('curl -s --max-time 6 http://127.0.0.1:8137/health') or '(无响应)')
print('  OneBot 3000 :', run('curl -s --max-time 6 -H "Authorization: Bearer REDACTED_BEARER" http://127.0.0.1:3000/get_status') or '(无响应)')

print('\n=== 3. 进程 ===')
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match \'bridge.js|hades_service|hades_kb_server|DeepSeek|NeroNet\' } | ForEach-Object { $_.ProcessId.ToString().PadLeft(7) + \'  \' + $_.Name.PadRight(22) + \'  \' + $_.CommandLine.Substring(0,[Math]::Min(60,$_.CommandLine.Length)) }"')[:2000])

print('\n=== 4. GPU ===')
print(run('nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader'))
print(run('nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader') or '  (无计算进程)')

print('\n=== 5. 当前 provider ===')
sftp = c.open_sftp()
import json
with sftp.open('/C:/qq-bridge/config.json', 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))
sftp.close()
print('  provider:', cfg['dsh'].get('provider'))
print('  model   :', cfg['dsh'].get('model'))
print('  agentPreset:', cfg.get('agentPreset'))

print('\n=== 6. bridge 最后活动 ===')
print(run('powershell -NoProfile -Command "(Get-Item C:\\qq-bridge\\logs\\bridge.out).LastWriteTime.ToString(\'yyyy-MM-dd HH:mm:ss\') + \'   大小 \' + [math]::Round((Get-Item C:\\qq-bridge\\logs\\bridge.out).Length/1KB,0) + \' KB\'"'))

print('\n=== 7. bridge 日志最后 20 行 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 20"')[:2200])
c.close()
