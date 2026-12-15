import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
# 1) 超算：重新提交 GGUF 转换
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 磁盘 ===")
print(run("df -h /home | tail -1"))
print("=== 清理上次转换的残留 ===")
print(run("rm -rf ~/hades/gguf/base-f16.gguf 2>/dev/null; du -sh ~/hades/gguf 2>/dev/null || echo '无'"))
print("\n=== 重新提交 GGUF 转换 ===")
print(run("cd ~ && sbatch hades/sbatch/hades_gguf.sbatch 2>&1"))
import time; time.sleep(10)
print(run("squeue -u $USER -o '%.8i %.12j %.8T'"))
c.close()
