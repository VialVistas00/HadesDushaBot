# -*- coding: utf-8 -*-
"""杜莎机器人全链路在线体检（只读）。"""
import os, io, sys, json, time, subprocess, urllib.request, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BRIDGE = r'C:\qq-bridge'
STATE = os.path.join(BRIDGE, 'state')
KB = r'D:\hades-kb'


def sh(cmd, timeout=15):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, timeout=timeout)
        out = (p.stdout or b'').decode('gbk', 'replace') + (p.stderr or b'').decode('gbk', 'replace')
        return out.strip()
    except Exception as e:
        return f'<{type(e).__name__}: {e}>'


def http(url, timeout=6):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except Exception as e:
        return None, f'{type(e).__name__}: {e}'


print('=' * 72)
print('本机时间:', time.strftime('%Y-%m-%d %H:%M:%S'))

print()
print('=== 1) 服务端口 ===')
st, body = http('http://127.0.0.1:8137/health')
print(f'  hades-kb 8137   : {"OK" if st == 200 else "DOWN"} status={st} {body[:120] if st else body}')
st2, body2 = http('http://127.0.0.1:3100/api/health')
print(f'  bridge 3100     : status={st2} {str(body2)[:100]}')

print()
print('=== 2) 监听端口（8137 / 3001 / 3100 / 49164）===')
net = sh('netstat -ano | findstr LISTENING')
for line in net.split('\n'):
    if re.search(r':(8137|3001|3100|49164)\b', line):
        print('  ', line.strip()[:110])

print()
print('=== 3) 关键进程 ===')
tl = sh('tasklist /fo csv /nh')
for want in ('node.exe', 'python.exe', 'DeepSeek'):
    rows = [l for l in tl.split('\n') if want.lower() in l.lower()]
    print(f'  {want}: {len(rows)} 个')
    for r in rows[:4]:
        parts = [p.strip('"') for p in r.split('","')]
        if len(parts) >= 5:
            print(f'      {parts[0]} pid={parts[1]} mem={parts[4]}')

print()
print('=== 4) 计划任务 HadesKB ===')
print('  ', sh('schtasks /query /tn HadesKB /fo csv /nh')[:200])

print()
print('=== 5) bridge.log（尾部）===')
p = os.path.join(STATE, 'bridge.log')
if os.path.isfile(p):
    t = open(p, encoding='utf-8', errors='ignore').read()
    lines = [l for l in t.split('\n') if l.strip()]
    print(f'  行数 {len(lines)} | mtime {time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p)))}')
    for l in lines[-12:]:
        print('   ', l[:170])
else:
    print('  !! 缺失', p)

print()
print('=== 6) 最近消息活动 ===')
act = os.path.join(STATE, 'qq-activity.log')
if os.path.isfile(act):
    lines = [l for l in open(act, encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
    print(f'  qq-activity.log 行数 {len(lines)} | mtime {time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(act)))}')
    for l in lines[-6:]:
        print('   ', l[:150])
else:
    print('  无 qq-activity.log')

tc = os.path.join(STATE, 'tool-calls.jsonl')
if os.path.isfile(tc):
    mt = time.localtime(os.path.getmtime(tc))
    print(f'  tool-calls.jsonl mtime {time.strftime("%Y-%m-%d %H:%M:%S", mt)} | size {os.path.getsize(tc)}')
    last = None
    with open(tc, encoding='utf-8', errors='ignore') as f:
        for line in f:
            try:
                d = json.loads(line)
                last = d
            except Exception:
                pass
    if last:
        print('   最后一条:', last.get('time'), '|', last.get('tool'), '| key =', last.get('key'))

print()
print('=== 7) kb.out 尾部 ===')
p = os.path.join(KB, '_work', 'kb.out')
if os.path.isfile(p):
    lines = [l for l in open(p, encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
    for l in lines[-5:]:
        print('   ', l[:170])
