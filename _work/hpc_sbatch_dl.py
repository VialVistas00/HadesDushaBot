import sys, time, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=45):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("--- 上次下载为什么停 ---")
print(run("tail -4 ~/hades_dl2.log 2>/dev/null")[:400])

sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_dl.sbatch"), "/home/cyp/hades_dl.sbatch")
sftp.close()

print("\n--- 提交 SLURM 下载作业 ---")
print(run("cd ~ && sbatch hades_dl.sbatch"))
time.sleep(8)
print(run("squeue -u $USER -o '%.8i %.14j %.8T %.10M'"))
c.close()
