# -*- coding: utf-8 -*-
"""测外网与镜像源的可用性/速度，决定装包和拉模型走哪条路。"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, PORT, USER, PWD = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 出网测试（5 秒超时）===')
targets = [
    ('pypi 官方', 'https://pypi.org/simple/'),
    ('浙大 pypi 镜像', 'https://mirrors.zju.edu.cn/pypi/web/simple/'),
    ('清华 pypi', 'https://pypi.tuna.tsinghua.edu.cn/simple/'),
    ('pytorch 官方', 'https://download.pytorch.org/whl/cu121/'),
    ('HF', 'https://huggingface.co'),
    ('hf-mirror', 'https://hf-mirror.com'),
    ('ModelScope', 'https://modelscope.cn'),
]
for name, url in targets:
    r = run("curl -s -o /dev/null -w '%{http_code} %{time_total}s' --max-time 8 '" + url + "'", t=20)
    print('  %-18s %s' % (name, r or '(超时)'))

print('\n=== pip 是否可用 ===')
print(' ', run('python3 -m pip --version 2>&1')[:120])
print(' ', run('python3 -c "import ensurepip; print(\'ensurepip ok\')" 2>&1')[:120])

print('\n=== 下载速度实测（浙大镜像首页，看响应）===')
r = run("curl -s -o /dev/null -w '%{http_code} in %{time_total}s' --max-time 12 "
        "'https://mirrors.zju.edu.cn/pypi/web/simple/numpy/' 2>&1", t=25)
print(' ', r[:150])

print('\n=== 磁盘：确认装 venv 的位置 ===')
print(' ', run("df -h /home | tail -1"))
print(' ', run("echo $HOME; ls -d ~/.venv* 2>/dev/null || echo '(无现有 venv)'"))

c.close()
