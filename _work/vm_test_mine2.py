# -*- coding: utf-8 -*-
"""验证虚拟机能否直接 import mine 挖源码。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


TEST = '''# -*- coding: utf-8 -*-
import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\\hades-kb\\tools")
import mine

qs = ["阿里阿德涅的纱线提升多少稀有度", "关羽形态怎么解锁", "神圣攻击的加成是多少"]
for q in qs:
    t0 = time.time()
    try:
        r = mine.mine(q, want_save=False)
        dt = time.time() - t0
        print("=== %s  (%.2fs, ok=%s) ===" % (q, dt, r.get("ok")))
        for cc in (r.get("conclusion") or [])[:3]:
            print("  *", cc[:240].replace("\\n", " "))
        print()
    except Exception as e:
        import traceback
        traceback.print_exc()
'''

sftp = c.open_sftp()
with sftp.open('D:/models/test_mine.py', 'w') as f:
    f.write(TEST.encode('utf-8'))
sftp.close()
print('已写入虚拟机 D:\\models\\test_mine.py')

out = run('C:\\Users\\HPCT\\tools\\python\\python.exe D:\\models\\test_mine.py 2>&1', t=300)
# 过滤掉进度条噪声
lines = [l for l in out.splitlines() if 'Warning' not in l and 'warn' not in l.lower()]
print('\n'.join(lines)[:2500])
c.close()
