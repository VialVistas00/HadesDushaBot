import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
for src, dst in ((r"D:\数据文件\项目\Hades杜莎bot\_work\train_qlora.py", "/home/cyp/hades/train/train_qlora.py"),
                 (r"D:\数据文件\项目\Hades杜莎bot\_work\hpc_train_v2.sbatch", "/home/cyp/hades/sbatch/hades_v2.sbatch")):
    sftp.put(src, dst)
sftp.close()
print("已上传训练脚本与 v2 提交脚本")
print("\n=== 提交 v2 训练 ===")
print("  " + run("cd ~ && sbatch hades/sbatch/hades_v2.sbatch 2>&1"))
time.sleep(25)
print("\n=== 启动检查 ===")
print(run("squeue -u $USER -o '%.8i %.10j %.8T %.8M'"))
print(run("cat ~/hades/train/slurm-v2-*.log 2>/dev/null | tail -8"))
c.close()
