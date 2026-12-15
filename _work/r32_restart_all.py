# -*- coding: utf-8 -*-
"""按新配置重启 DSH 与 bridge（计划任务方式，HPCT 身份），并做最终状态确认。"""
import io, sys, os, time, socket, subprocess, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def run(args, timeout=90):
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout)
        return ((r.stdout or b'').decode('gbk', 'replace') + (r.stderr or b'').decode('gbk', 'replace')).strip()
    except Exception as e:
        return f'<{e}>'


def pids_of(port):
    out = run(['netstat', '-ano'])
    pids = set()
    for line in out.split('\n'):
        if f':{port} ' in line and 'LISTENING' in line:
            p = line.split()[-1]
            if p.isdigit():
                pids.add(p)
    return pids


def port_open(port, host='127.0.0.1'):
    s = socket.socket(); s.settimeout(1)
    try:
        s.connect((host, port)); return True
    except Exception:
        return False
    finally:
        s.close()


print('=== 停 DSH ===')
for p in pids_of(3080):
    print('  kill', p, run(['taskkill', '/PID', p, '/T', '/F'])[:80])
run(['schtasks', '/end', '/tn', 'DSHBoot'])
time.sleep(2)
print('  run DSHBoot:', run(['schtasks', '/run', '/tn', 'DSHBoot'])[:80])
for i in range(20):
    time.sleep(2)
    if port_open(3080):
        print(f'  [OK] 3080 就绪（{2*(i+1)}s）')
        break
else:
    print('  [!!] 3080 未就绪')

print()
print('=== 停 bridge ===')
out = run(['tasklist', '/fi', 'imagename eq node.exe', '/fo', 'csv', '/nh'])
killed = 0
for line in out.split('\n'):
    parts = [x.strip('"') for x in line.split('","')]
    if len(parts) >= 2 and parts[0] == 'node.exe':
        pid = parts[1]
        # 只杀 bridge（命令行含 src\bridge.js 的），保留 OneBot
        cmd = run(['powershell', '-NoProfile', '-Command',
                   f"(Get-CimInstance Win32_Process -Filter \"ProcessId={pid}\").CommandLine"])
        if 'bridge.js' in cmd:
            print('  kill', pid, run(['taskkill', '/PID', pid, '/F'])[:60])
            killed += 1
print('  杀掉 bridge 进程数:', killed)
run(['schtasks', '/end', '/tn', 'BridgeBoot'])
time.sleep(2)
print('  run BridgeBoot:', run(['schtasks', '/run', '/tn', 'BridgeBoot'])[:80])
for i in range(20):
    time.sleep(2)
    if port_open(3100):
        print(f'  [OK] 3100 就绪（{2*(i+1)}s）')
        break

time.sleep(3)
print()
print('=== bridge.log 尾部 12 行 ===')
lines = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-12:]:
    print('  ', l[:170])

print()
print('=== 端口 ===')
for port in (3080, 3100, 3001, 8137):
    print(f'  {port}: ' + ('LISTENING' if port_open(port) else 'DOWN'))
