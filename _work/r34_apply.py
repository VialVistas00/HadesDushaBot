# -*- coding: utf-8 -*-
"""合并蜜酒条目 → 重启 hades-kb(8137) → 重启 DSH → 验证。"""
import io, sys, os, time, socket, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PY = r'C:\Users\HPCT\tools\python\python.exe'
DSH = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'


def run(args, timeout=180):
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout)
        return ((r.stdout or b'').decode('utf-8', 'replace') + (r.stderr or b'').decode('gbk', 'replace')).strip()
    except Exception as e:
        return f'<{e}>'


def up(port):
    s = socket.socket(); s.settimeout(1)
    try:
        s.connect(('127.0.0.1', port)); return True
    except Exception:
        return False
    finally:
        s.close()


print('=== merge_faq ===')
print(run([PY, r'D:\hades-kb\tools\merge_faq.py']))

print()
print('=== 重启 hades-kb 8137 ===')
run(['schtasks', '/end', '/tn', 'HadesKB'])
time.sleep(2)
run(['schtasks', '/run', '/tn', 'HadesKB'])
for i in range(15):
    time.sleep(2)
    if up(8137):
        print(f'  [OK] 8137 就绪（{2*(i+1)}s）')
        break
else:
    print('  [!!] 8137 未就绪')

print()
print('=== 重启 DSH ===')
out = run(['netstat', '-ano'])
for line in out.split('\n'):
    if ':3080 ' in line and 'LISTENING' in line:
        pid = line.split()[-1]
        if pid.isdigit():
            print('  kill', pid, run(['taskkill', '/PID', pid, '/T', '/F'])[:60])
run(['schtasks', '/end', '/tn', 'DSHBoot'])
time.sleep(2)
run(['schtasks', '/run', '/tn', 'DSHBoot'])
for i in range(20):
    time.sleep(2)
    if up(3080):
        print(f'  [OK] 3080 就绪（{2*(i+1)}s）')
        break

print()
print('=== 验证 lookup(蜜酒) ===')
sys.path.insert(0, r'D:\hades-kb\tools')
import importlib
import recipe_lookup as rl
importlib.reload(rl)
for q in ('蜜酒', '怎么获得蜜酒', '蜜酒有什么用', '蜜露'):
    r = rl.lookup(q)
    print(f'  [{q}] -> ' + (f'{r.get("id")} | {r.get("title")}' if r else '未命中'))

print()
print('=== dump-config 是否含【快】==')
try:
    r = subprocess.run([DSH, '--profile', 'web', '--dump-config'], capture_output=True, timeout=180)
    o = (r.stdout or b'').decode('utf-8', 'replace')
    print('  含「快 —— 群友在等」:', '快 —— 群友在等' in o)
    print('  含「90 秒」:', '90 秒' in o)
    print('  含「只管 Hades 的事」:', '只管 Hades 的事' in o)
except Exception as e:
    print('  <err>', e)

print()
print('=== 端口 ===')
for p in (3080, 3100, 3001, 8137):
    print(f'  {p}: ' + ('LISTENING' if up(p) else 'DOWN'))
