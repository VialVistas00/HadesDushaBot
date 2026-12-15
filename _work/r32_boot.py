# -*- coding: utf-8 -*-
"""通过计划任务以 HPCT 身份启动 DSH web 服务，并等待 3080 就绪。"""
import io, sys, subprocess, time, os, socket
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BAT = r'C:\qq-bridge\start-dshweb.bat'
LOG = r'C:\qq-bridge\logs\dshweb.out'


def run(args, timeout=60):
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout)
        return ((r.stdout or b'').decode('gbk', 'replace') + (r.stderr or b'').decode('gbk', 'replace')).strip()
    except Exception as e:
        return f'<{e}>'


print('[create]', run(['schtasks', '/create', '/tn', 'DSHBoot', '/tr', BAT, '/sc', 'once', '/st', '00:00', '/f']))
print('[run]   ', run(['schtasks', '/run', '/tn', 'DSHBoot']))

def port_open(host, port, timeout=1.0):
    s = socket.socket()
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        s.close()

for i in range(24):
    time.sleep(2)
    if port_open('127.0.0.1', 3080):
        print(f'[OK] 3080 已监听（等待 {2*(i+1)} 秒）')
        break
    print(f'  …{2*(i+1)}s 未就绪')
else:
    print('[!!] 30 秒内 3080 未监听')

print()
print('=== dshweb.out 尾部 ===')
if os.path.isfile(LOG):
    lines = open(LOG, encoding='utf-8', errors='ignore').read().split('\n')
    for l in lines[-25:]:
        print('  ', l[:180])
else:
    print('  (无日志文件)')
