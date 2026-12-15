# -*- coding: utf-8 -*-
"""通过虚拟机跳板操作宿主：腾空间 + 重启 GGUF 转换。"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 当前空间 ===')
print(run('df -h /home | tail -1'))

print('\n=== 删 3B 模型（5.9G，本次不用）===')
print(run('rm -rf ~/models/Qwen2.5-3B-Instruct && echo deleted'))
print(run('df -h /home | tail -1'))

print('\n=== 清理旧日志与临时 ===')
print(run('rm -f ~/hades/train/slurm-*.err ~/hades/logs/hades_dl*.log 2>/dev/null; '
          'rm -rf ~/hades/gguf/base-f16.gguf ~/hades/gguf/llama.cpp/build 2>/dev/null; echo cleaned'))
print(run('df -h /home | tail -1'))

print('\n=== 剩余大件 ===')
print(run('du -sh ~/models/* ~/hades/train/out/* ~/hades/gguf 2>/dev/null | sort -h'))

print('\n=== 提交 GGUF 转换 ===')
print(run('cd ~ && sbatch hades/sbatch/hades_gguf.sbatch 2>&1'))
time.sleep(10)
print(run('squeue -u $USER -o "%.8i %.12j %.8T"'))
c.close()
