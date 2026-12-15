# -*- coding: utf-8 -*-
"""排查 sbatch 资源请求为什么被拒。"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 节点真实资源 ===')
print(run("scontrol show node hzcu-hpct | grep -E 'CPUTot|CPUAlloc|RealMemory|AllocMem|FreeMem|Gres|State'"))

print('\n=== 分区限制 ===')
print(run("scontrol show partition short | grep -E 'Name|MaxTime|MaxNodes|AllowGroups|TRES|QoS|State'"))

print('\n=== 测试几种提交组合（--test-only 不真跑）===')
tests = [
    ("只指定分区", "--partition=short --test-only /home/cyp/hades/sbatch/hades_train.sbatch"),
    ("gpu:1 + mem16G", "--partition=short --gres=gpu:1 --mem=16G --cpus-per-task=4 --test-only /home/cyp/hades/sbatch/hades_train.sbatch"),
    ("gpu:RTX4090:1", "--partition=short --gres=gpu:RTX4090:1 --mem=16G --cpus-per-task=4 --test-only /home/cyp/hades/sbatch/hades_train.sbatch"),
    ("无gres 无mem", "--partition=short --gres=gpu:1 --test-only /home/cyp/hades/sbatch/hades_train.sbatch"),
]
for name, args in tests:
    r = run("cd ~ && sbatch " + args + " 2>&1")
    print('  %-18s %s' % (name, r[:160].replace('\n', ' ')))

print('\n=== 当前 sbatch 里的资源行 ===')
print(run("grep '^#SBATCH' ~/hades/sbatch/hades_train.sbatch"))
c.close()
