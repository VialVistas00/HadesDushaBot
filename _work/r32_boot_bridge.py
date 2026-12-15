# -*- coding: utf-8 -*-
"""用计划任务拉起 bridge，并确认它连上 DSH + 选了 intern 模型。"""
import io, sys, subprocess, time, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BAT = r'C:\qq-bridge\start.bat'
LOG = r'C:\qq-bridge\state\bridge.log'


def run(args, timeout=90):
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout)
        return ((r.stdout or b'').decode('gbk', 'replace') + (r.stderr or b'').decode('gbk', 'replace')).strip()
    except Exception as e:
        return f'<{e}>'


print('[create]', run(['schtasks', '/create', '/tn', 'BridgeBoot', '/tr', BAT, '/sc', 'once', '/st', '00:00', '/f']))
print('[run]   ', run(['schtasks', '/run', '/tn', 'BridgeBoot']))

for i in range(15):
    time.sleep(2)
    out = run(['tasklist', '/fi', 'imagename eq node.exe', '/fo', 'csv', '/nh'])
    n = out.count('node.exe')
    print(f'  {2*(i+1):2d}s  node 进程 {n} 个')
    if n >= 2:
        break

print()
print('=== bridge.log 尾部 20 行 ===')
lines = [l for l in open(LOG, encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
print('总行数', len(lines))
for l in lines[-20:]:
    print('  ', l[:180])
