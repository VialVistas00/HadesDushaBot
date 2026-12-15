# -*- coding: utf-8 -*-
"""连超算做环境体检（只读，不启动任何训练）。"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, PORT, USER = '10.61.190.8', 9446, 'cyp'
PWD = 'xxxx8XXXX'

CMDS = [
    ('主机', 'hostname; uname -a'),
    ('CPU/内存', 'nproc; free -g | head -3'),
    ('GPU', 'nvidia-smi --query-gpu=index,name,memory.total,driver_version --format=csv,noheader 2>&1 | head -12'),
    ('GPU 进程', 'nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>&1 | head -5'),
    ('磁盘', 'df -h ~ / /tmp 2>/dev/null | head -6'),
    ('Python', 'which python3; python3 -V 2>&1'),
    ('CUDA', 'nvcc --version 2>&1 | tail -2; echo ---; echo $CUDA_HOME'),
    ('pip 包', 'python3 -m pip list 2>/dev/null | grep -iE "^(torch|transformers|peft|trl|datasets|accelerate|bitsandbytes|vllm|flash)" '),
    ('用户目录', 'pwd; ls -la ~ | head -15'),
    ('调度器', 'which sbatch srun qsub 2>/dev/null; echo ---; (sinfo 2>/dev/null | head -5)'),
]

try:
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, port=PORT, username=USER, password=PWD, timeout=20,
              allow_agent=False, look_for_keys=False)
    print('连接成功: %s@%s:%d\n' % (USER, HOST, PORT))
except Exception as e:
    print('连接失败:', type(e).__name__, e)
    sys.exit(1)

for name, cmd in CMDS:
    print('=' * 66)
    print('#', name)
    try:
        stdin, stdout, stderr = c.exec_command(cmd, timeout=40)
        out = stdout.read().decode('utf-8', 'replace').strip()
        err = stderr.read().decode('utf-8', 'replace').strip()
        if out:
            for l in out.splitlines()[:18]:
                print(' ', l[:170])
        if err and 'not found' not in err.lower():
            for l in err.splitlines()[:4]:
                print(' !', l[:170])
    except Exception as e:
        print(' 执行失败:', e)

c.close()
print('\n完成（未启动任何训练任务）')
