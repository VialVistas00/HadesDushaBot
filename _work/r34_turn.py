# -*- coding: utf-8 -*-
"""@ 之后 turn 有没有跑起来：看 tool-calls、DSH 会话文件、bridge 进程状态。"""
import io, sys, os, json, time, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def st(p):
    if not os.path.isfile(p):
        return 'MISSING'
    return time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))) + f' ({os.path.getsize(p)}B)'

print('现在时间:', time.strftime('%H:%M:%S'))
print()
print('=== 相关文件 mtime ===')
files = [
    r'C:\qq-bridge\state\tool-calls.jsonl',
    r'C:\qq-bridge\state\bridge.log',
    r'C:\qq-bridge\state\token-usage.jsonl',
    r'C:\qq-bridge\state\sessions.json',
    r'C:\Users\HPCT\.dsh\sessions\--C-qq-bridge-workspace--\qqb-g-433850751-a48d3b75779d0b0c2ce376cb80a28ec5\session.v4.jsonl.zstd',
    r'C:\Users\HPCT\.dsh\storages\session_projcache\sessions\qqb-g-433850751-a48d3b75779d0b0c2ce376cb80a28ec5.json',
]
for f in files:
    print(f'  {st(f):>22}  {os.path.basename(f)}')

print()
print('=== tool-calls.jsonl 最后 5 条 ===')
p = r'C:\qq-bridge\state\tool-calls.jsonl'
rows = []
with open(p, encoding='utf-8', errors='ignore') as f:
    for line in f:
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
print('  总', len(rows))
for d in rows[-5:]:
    print('  ', d.get('time'), '|', d.get('tool'), '|', str(d.get('args'))[:120])

print()
print('=== bridge.log 最后 8 行（重读）===')
lines = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines[-8:]:
    print('  ', l[:200])

print()
print('=== bridge 进程 CPU/内存 ===')
out = subprocess.run(['powershell', '-NoProfile', '-Command',
                      "Get-Process node -ErrorAction SilentlyContinue | Select-Object Id,CPU,WS,StartTime | Format-Table -AutoSize | Out-String -Width 100"],
                     capture_output=True, timeout=40)
print((out.stdout or b'').decode('utf-8', 'replace'))
