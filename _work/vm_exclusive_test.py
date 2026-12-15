# -*- coding: utf-8 -*-
"""停服务独占 GPU 测真实速度，测完再起回来。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=600):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 停服务，让 GPU 空出来 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(5)
print('  显存:', run('nvidia-smi --query-gpu=memory.used --format=csv,noheader'))

print('\n=== 独占测速 ===')
out = run('D:\\venvs\\hades-infer\\Scripts\\python.exe D:\\models\\diag_speed.py 2>&1', t=600)
for l in out.splitlines():
    if any(k in l for k in ('加载', '参数设备', 'attn', 'prompt', 'max_new', 'Error')):
        print(' ', l[:200])
print('\n  测完显存:', run('nvidia-smi --query-gpu=memory.used --format=csv,noheader'))

print('\n=== 把服务起回来 ===')
run('schtasks /run /tn HadesSvc 2>&1', t=60)
for i in range(24):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    if '"ok"' in h:
        print('  [%3ds] 已恢复' % ((i + 1) * 10))
        break
c.close()
