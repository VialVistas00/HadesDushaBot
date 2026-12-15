# -*- coding: utf-8 -*-
"""上传修正版训练脚本，先在本地验证 labels 有梯度，再提交。"""
import sys, time, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


sftp = c.open_sftp()
sftp.put(os.path.join(r'D:\数据文件\项目\Hades杜莎bot\_work', 'train_qlora.py'),
         '/home/cyp/hades/train/train_qlora.py')
sftp.close()
print('修正版脚本已上传')

print('\n=== 提交前先验数据构造（30 秒，不占 GPU）===')
print(run("cd ~ && source ~/.venv-hades/bin/activate && "
          "python -c \"exec(open('hades/train/train_qlora.py').read().split('bnb = ')[0])\" 2>&1 | tail -8"))

print('\n=== 提交训练 ===')
print('  ' + run("cd ~ && sbatch hades/sbatch/hades_train.sbatch 2>&1"))
time.sleep(10)
print(run("squeue -u $USER -o '%.8i %.12j %.8T %.8M'") or '(空)')
c.close()
