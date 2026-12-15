import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_gguf.sbatch"), "/home/cyp/hades/sbatch/hades_gguf.sbatch")
sftp.close()
print("=== 提交 GGUF 转换 ===")
print("  " + run("cd ~ && sbatch hades/sbatch/hades_gguf.sbatch 2>&1"))
time.sleep(20)
print(run("squeue -u $USER -o '%.8i %.12j %.8T %.8M'"))
print("\n=== 起始日志 ===")
print(run("cat ~/hades/train/gguf-*.log 2>/dev/null | tail -10")[:900])
c.close()
