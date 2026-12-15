# -*- coding: utf-8 -*-
"""只重启 DSH，并确认新 preset 规则已被加载。"""
import io, sys, os, time, socket, subprocess, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DSH = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'


def run(args, timeout=120):
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout)
        return ((r.stdout or b'').decode('gbk', 'replace') + (r.stderr or b'').decode('gbk', 'replace')).strip()
    except Exception as e:
        return f'<{e}>'


def pids_of(port):
    out = run(['netstat', '-ano'])
    return {l.split()[-1] for l in out.split('\n') if f':{port} ' in l and 'LISTENING' in l and l.split()[-1].isdigit()}


def up(port):
    s = socket.socket(); s.settimeout(1)
    try:
        s.connect(('127.0.0.1', port)); return True
    except Exception:
        return False
    finally:
        s.close()


print('=== 停 DSH ===')
for p in pids_of(3080):
    print('  kill', p, run(['taskkill', '/PID', p, '/T', '/F'])[:70])
run(['schtasks', '/end', '/tn', 'DSHBoot'])
time.sleep(2)
print('  run:', run(['schtasks', '/run', '/tn', 'DSHBoot'])[:70])
for i in range(20):
    time.sleep(2)
    if up(3080):
        print(f'  [OK] 3080 就绪（{2*(i+1)}s）')
        break
else:
    print('  [!!] 3080 未就绪')

print()
print('=== dump-config 检查新规则 ===')
try:
    r = subprocess.run([DSH, '--profile', 'web', '--dump-config'], capture_output=True, timeout=180)
    out = (r.stdout or b'').decode('utf-8', 'replace')
except Exception as e:
    out = f'<{e}>'
print('  含「只管 Hades 的事」:', '只管 Hades 的事' in out)
print('  含「静默收尾」:', '静默收尾' in out)
print('  含「不回答、不评论、不接话」:', '不回答、不评论、不接话' in out)
for line in out.split('\n'):
    if '只管 Hades' in line or '最高优先级的筛选' in line:
        print('   ', line.strip()[:100])

time.sleep(3)
print()
print('=== 端口 ===')
for port in (3080, 3100, 3001, 8137):
    print(f'  {port}: ' + ('LISTENING' if up(port) else 'DOWN'))
print()
print('=== bridge.log 尾部 6 行 ===')
lines = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-6:]:
    print('  ', l[:160])
