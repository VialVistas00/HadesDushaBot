# -*- coding: utf-8 -*-
"""加大 CPU 核数重跑。先测前 30 步速度，没改善就回退。"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 1. 停掉当前作业 555 ===')
print('  ' + run("scancel 555 2>&1; echo done"))
time.sleep(6)
print('  队列: ' + (run("squeue -u $USER -h -o '%T'") or '空'))

print('\n=== 2. 改 sbatch：4 核 -> 32 核 ===')
run("sed -i 's/--cpus-per-task=4/--cpus-per-task=32/' ~/hades/sbatch/hades_train.sbatch")
print(run("grep '^#SBATCH' ~/hades/sbatch/hades_train.sbatch"))

print('\n=== 3. 改 dataloader workers ===')
# 4 -> 8：核多了，数据供给要跟上
run("sed -i 's/dataloader_num_workers=2/dataloader_num_workers=8/' ~/hades/train/train_qlora.py")
print('  ' + run("grep -n 'dataloader_num_workers' ~/hades/train/train_qlora.py"))

print('\n=== 4. 重新提交 ===')
print('  ' + run("cd ~ && sbatch hades/sbatch/hades_train.sbatch 2>&1"))
time.sleep(12)
j = run("squeue -u $USER -h -o '%i' ").strip().split('\n')[0] if run("squeue -u $USER -h -o '%i'").strip() else ''
print('  作业: ' + (j or '(空)'))
print(run("squeue -u $USER -o '%.8i %.12j %.8T %.8M'"))
c.close()
