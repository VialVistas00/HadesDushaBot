# -*- coding: utf-8 -*-
"""确认：GPU 占用是谁、有没有 conda/venv、磁盘余量够不够装环境。"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, PORT, USER, PWD = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'

CMDS = [
    ('GPU 上是谁', 'nvidia-smi 2>&1 | tail -14'),
    ('conda / venv', 'which conda mamba micromamba 2>/dev/null; ls -d ~/miniconda3 ~/anaconda3 ~/.venv* 2>/dev/null; echo "---"; python3 -m venv --help >/dev/null 2>&1 && echo "venv 可用"'),
    ('/home 用量', 'du -sh ~/* 2>/dev/null | sort -rh | head -8'),
    ('可用 inode/空间', 'df -i /home | tail -1; df -h /home | tail -1'),
    ('我的 SLURM 配额', 'sacctmgr show assoc user=$USER format=account,partition,grpcpu,grpmem 2>&1 | head -8'),
    ('当前队列', 'squeue -a 2>&1 | head -8'),
    ('网络代理', 'echo "http_proxy=$http_proxy"; echo "pip index:"; cat ~/.pip/pip.conf 2>/dev/null || cat ~/.config/pip/pip.conf 2>/dev/null || echo "(无自定义源)"'),
    ('模型缓存位', 'ls -d ~/.cache/huggingface 2>/dev/null && du -sh ~/.cache/huggingface 2>/dev/null; echo "---"; echo $HF_HOME'),
]

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, timeout=20,
          allow_agent=False, look_for_keys=False)

for name, cmd in CMDS:
    print('=' * 62)
    print('#', name)
    try:
        _, out, err = c.exec_command(cmd, timeout=60)
        o = out.read().decode('utf-8', 'replace').strip()
        e = err.read().decode('utf-8', 'replace').strip()
        if o:
            for l in o.splitlines()[:16]:
                print(' ', l[:165])
        if e and 'not found' not in e.lower() and 'No such' not in e:
            for l in e.splitlines()[:3]:
                print(' !', l[:165])
    except Exception as ex:
        print(' 失败:', ex)

c.close()
