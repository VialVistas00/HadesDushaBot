# -*- coding: utf-8 -*-
"""按准确长度续传 torch wheel，然后安装验证。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=900):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


FIX = r'''# -*- coding: utf-8 -*-
"""续传到准确长度（按 Content-Length），再报告完整性。"""
import os, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

URL = "https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp313-cp313-win_amd64.whl"
DEST = r"D:\\venvs\\wheels\\torch-2.6.0+cu124-cp313-cp313-win_amd64.whl"

# 先拿真实长度
req = urllib.request.Request(URL, method="HEAD")
with urllib.request.urlopen(req, timeout=60) as r:
    total = int(r.headers.get("Content-Length") or 0)
print("目标大小 %d 字节 (%.0f MiB)" % (total, total / 2**20), flush=True)

have = os.path.getsize(DEST) if os.path.exists(DEST) else 0
print("已有 %d 字节 (%.0f MiB)，差 %d" % (have, have / 2**20, total - have), flush=True)

for attempt in range(30):
    have = os.path.getsize(DEST) if os.path.exists(DEST) else 0
    if have >= total:
        break
    req = urllib.request.Request(URL)
    req.add_header("Range", "bytes=%d-" % have)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            with open(DEST, "ab") as f:
                while True:
                    chunk = r.read(1048576)
                    if not chunk:
                        break
                    f.write(chunk)
    except Exception as e:
        print("  第 %d 轮中断 %s，继续" % (attempt + 1, str(e)[:60]), flush=True)
        time.sleep(3)

final = os.path.getsize(DEST)
print("完成 %d / %d 字节  %s" % (final, total, "OK" if final == total else "不完整"), flush=True)
'''
sftp = c.open_sftp()
with sftp.open('D:/models/fix_dl.py', 'w') as f:
    f.write(FIX.encode('utf-8'))
sftp.close()

print('=== 续传补齐 ===')
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe D:\\models\\fix_dl.py 2>&1', t=900)[-800:])

print('\n=== 安装 ===')
PY = r'D:\venvs\hades-infer\Scripts\python.exe'
WHL = r'D:\venvs\wheels\torch-2.6.0+cu124-cp313-cp313-win_amd64.whl'
print(run('"%s" -m pip install --no-deps "%s" 2>&1' % (PY, WHL), t=900)[-700:])

print('\n=== 验证 ===')
print(run('"%s" -c "import torch;print(\'torch\',torch.__version__);'
          'print(\'cuda\',torch.cuda.is_available());'
          'print(\'dev\',torch.cuda.get_device_name(0) if torch.cuda.is_available() else \'-\')" 2>&1' % PY, t=300)[:600])
c.close()
