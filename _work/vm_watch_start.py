# -*- coding: utf-8 -*-
"""后台启动服务，只盯错误和就绪信号。"""
import os, sys, time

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


# 清日志，便于看新一轮
run('powershell -NoProfile -Command "Remove-Item D:\\models\\service.log -Force -EA SilentlyContinue"', t=30)
print('已清空日志')

print('\n=== 用计划任务启动 ===')
print('  ', run('schtasks /run /tn HadesSvc 2>&1', t=60))

print('\n=== 盯 150 秒 ===')
for i in range(15):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    port = run('netstat -ano | findstr ":8090" | findstr LISTENING', t=20)
    log = run('powershell -NoProfile -Command "if(Test-Path D:\\models\\service.log){ Get-Content D:\\models\\service.log | Select-String -Pattern \'Traceback|Error|error|ready|mine|中文名\' | Select-Object -Last 4 }"', t=30)
    tag = '就绪' if '"ok"' in h else ('监听中' if port else '未起')
    print('  [%3ds] %s' % ((i + 1) * 10, tag))
    if log.strip():
        for l in log.splitlines()[-2:]:
            print('        ', l.strip()[:150])
    if '"ok"' in h:
        break
c.close()
