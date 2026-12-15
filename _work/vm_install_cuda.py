# -*- coding: utf-8 -*-
"""等 torch 下完 -> 装进 venv -> 验证 CUDA 可用。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=600):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


def size_mb():
    r = run('powershell -NoProfile -Command "if(Test-Path D:\\venvs\\wheels\\torch-cu124.whl){[math]::Round((Get-Item D:\\venvs\\wheels\\torch-cu124.whl).Length/1MB,0)}else{0}"', t=40)
    try:
        return int(r.strip())
    except Exception:
        return 0


print('=== 等 torch 下载完成（最多 12 分钟）===')
prev = size_mb()
print('  当前 %d MB' % prev)
for i in range(72):
    time.sleep(10)
    cur = size_mb()
    if i % 6 == 0:
        print('  [%dm] %d MB' % ((i + 1) * 10 // 60, cur))
    if cur >= 2400:
        print('  下载完成 %d MB' % cur)
        break
    if cur == prev and i > 12:
        print('  停滞，尝试重新触发下载')
        run('schtasks /run /tn HadesTorchDl 2>&1', t=60)
    prev = cur
else:
    print('  超时，当前 %d MB' % size_mb())

print('\n=== 装进 venv（不动系统 python，避免影响 HadesKB）===')
WHL = r'D:\venvs\wheels\torch-cu124.whl'
PY = r'D:\venvs\hades-infer\Scripts\python.exe'
print(run('"%s" -m pip install --no-deps "%s" 2>&1' % (PY, WHL), t=900)[-800:])

print('\n=== 补依赖（走浙大镜像）===')
print(run('"%s" -m pip install -q filelock typing-extensions networkx jinja2 fsspec sympy '
          'transformers "peft" accelerate fastapi uvicorn sentencepiece protobuf '
          '-i https://mirrors.zju.edu.cn/pypi/web/simple 2>&1' % PY, t=900)[-500:])

print('\n=== 验证 CUDA ===')
print(run('"%s" -c "import torch;print(\'torch\',torch.__version__);print(\'cuda\',torch.cuda.is_available());'
          'print(\'dev\',torch.cuda.get_device_name(0) if torch.cuda.is_available() else \'-\');'
          'print(\'vram\',round(torch.cuda.get_device_properties(0).total_memory/2**30,1) if torch.cuda.is_available() else 0)" 2>&1' % PY, t=180)[:600])
c.close()
