# -*- coding: utf-8 -*-
"""启动服务并耐心等（加载需要 2-3 分钟）。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=200):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 清掉可能残留的进程 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    print('  kill', pid, run('taskkill /F /PID %s /T 2>&1' % pid, t=60)[:40])
time.sleep(3)

print('\n=== 启动 ===')
print('  ', run('schtasks /run /tn HadesSvc 2>&1', t=60))

print('\n=== 等（最多 4 分钟，加载慢是正常的）===')
for i in range(24):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    if '"ok"' in r:
        print('  [%3ds] 就绪' % ((i + 1) * 10))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))
else:
    print('  !! 4 分钟没起来，看日志')
    print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 8"')[:600])

print('\n=== 流式自测（DSH 用的就是这种）===')
r = run('curl -s --max-time 180 -N -X POST http://127.0.0.1:8090/v1/chat/completions '
        '-H "Content-Type: application/json" -H "Authorization: Bearer sk-local" '
        '-d "{\\"messages\\":[{\\"role\\":\\"user\\",\\"content\\":\\"你叫什么\\"}],'
        '\\"max_tokens\\":30,\\"stream\\":true}" 2>&1', t=200)
print(r[:900] if r else '(空响应)')
c.close()
