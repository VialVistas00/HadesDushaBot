# -*- coding: utf-8 -*-
"""修正 wheel 文件名并安装。"""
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


print('=== 重命名为 pip 认识的名字 ===')
print(run('powershell -NoProfile -Command "Move-Item D:\\venvs\\wheels\\torch-cu124.whl '
          'D:\\venvs\\wheels\\torch-2.6.0+cu124-cp313-cp313-win_amd64.whl -Force; '
          'Get-ChildItem D:\\venvs\\wheels | ForEach-Object { $_.Name + \'  \' + [math]::Round($_.Length/1MB,0) + \' MB\' }"', t=120))

PY = r'D:\venvs\hades-infer\Scripts\python.exe'
WHL = r'D:\venvs\wheels\torch-2.6.0+cu124-cp313-cp313-win_amd64.whl'

print('\n=== 安装（可能要几分钟）===')
print(run('"%s" -m pip install --no-deps "%s" 2>&1' % (PY, WHL), t=900)[-600:])

print('\n=== 补 torch 的运行时依赖 ===')
print(run('"%s" -m pip install -q filelock typing-extensions networkx jinja2 fsspec sympy '
          'mpmath -i https://mirrors.zju.edu.cn/pypi/web/simple 2>&1' % PY, t=600)[-400:])

print('\n=== 验证 CUDA ===')
print(run('"%s" -c "import torch;print(\'torch\',torch.__version__);'
          'print(\'cuda\',torch.cuda.is_available());'
          'print(\'dev\',torch.cuda.get_device_name(0) if torch.cuda.is_available() else \'-\');'
          'print(\'vram\',round(torch.cuda.get_device_properties(0).total_memory/2**30,1) if torch.cuda.is_available() else 0)" 2>&1' % PY, t=300)[:700])
c.close()
