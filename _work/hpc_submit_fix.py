# -*- coding: utf-8 -*-
"""按节点实际可用资源调整后提交训练。"""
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


# 节点 FreeMem 只有 2.2G，48G 被拒。逐档试探能过多少
print('=== 试不同 mem 档位（--test-only）===')
for mem in ('32G', '24G', '16G'):
    r = run("cd ~ && sbatch --partition=short --gres=gpu:1 --cpus-per-task=4 "
            "--mem=" + mem + " --test-only hades/sbatch/hades_train.sbatch 2>&1")
    ok = 'to start at' in r
    print('  mem=%-5s %s' % (mem, '可提交' if ok else r[:110]))
    if ok:
        best = mem
        break

print('\n=== 写入可用配置 ===')
cfg = run("cat ~/hades/sbatch/hades_train.sbatch")
cfg = cfg.replace('--gres=gpu:rtx4090:1', '--gres=gpu:1')
cfg = cfg.replace('--mem=48G', '--mem=' + best)
cfg = cfg.replace('--cpus-per-task=8', '--cpus-per-task=4')
# 内存紧，让 dataloader 别起太多 worker
cfg = cfg.replace('#SBATCH --time=1:40:00',
                  '#SBATCH --time=1:40:00\n#SBATCH --exclusive=user')
sftp = c.open_sftp()
with sftp.open('/home/cyp/hades/sbatch/hades_train.sbatch', 'w') as f:
    f.write(cfg)
sftp.close()
print(run("grep '^#SBATCH' ~/hades/sbatch/hades_train.sbatch"))

print('\n=== 正式提交 ===')
print('  ' + run("cd ~ && sbatch hades/sbatch/hades_train.sbatch 2>&1"))
time.sleep(12)
print('\n=== 队列 ===')
print(run("squeue -u $USER -o '%.8i %.14j %.8T %.10M %.6R'") or '(空)')
c.close()
