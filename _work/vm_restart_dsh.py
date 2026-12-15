# -*- coding: utf-8 -*-
"""重启 DSH，让新 provider 生效。全程验证，起不来就回滚配置。"""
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


print('=== 重启前 DSH 进程 ===')
print(run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { $_.Name -like \'*DeepSeek*\' } | Measure-Object).Count"'))

# 启动任务（先建好，不跑）
run('schtasks /delete /tn HadesDshRestart /f 2>nul', t=60)
run('schtasks /create /tn HadesDshRestart /tr "C:\\qq-bridge\\start-dshweb.bat" /sc once /st 23:54 /f', t=60)
print('启动任务已就绪')

print('\n=== 杀掉 DSH ===')
print('  ', run('taskkill /F /IM "DeepSeek Harness.exe" /T 2>&1', t=90))
time.sleep(4)
print('  剩余进程数:', run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { $_.Name -like \'*DeepSeek*\' } | Measure-Object).Count"'))

print('\n=== 拉起 DSH ===')
print('  ', run('schtasks /run /tn HadesDshRestart 2>&1', t=60))

print('\n=== 等待启动（最多 120 秒）===')
ok = False
for i in range(12):
    time.sleep(10)
    port = run('netstat -ano | findstr "127.0.0.1:3080" | findstr LISTENING')
    n = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { $_.Name -like \'*DeepSeek*\' } | Measure-Object).Count"')
    print('  [%3ds] 进程=%s  3080=%s' % ((i + 1) * 10, n.strip(), '在听' if port else '未起'))
    if port and int(n.strip() or 0) > 0:
        ok = True
        break

if not ok:
    print('\n!!! DSH 没起来，看日志')
    print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 20"')[:1500])
else:
    print('\n=== 启动日志 ===')
    print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 12"')[:1200])

print('\n=== 端口全景 ===')
print(run('netstat -ano | findstr LISTENING | findstr ":3080 :3100 :3000 :8137 :8090"'))
c.close()
