import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_readme.md"), "/home/cyp/hades/README.md")
sftp.close()
print("README 已写入 ~/hades/README.md")
print("\n=== 7B 下载进度 ===")
print(run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1"))
print(run("ls ~/models/Qwen2.5-7B-Instruct/*.incomplete 2>/dev/null | wc -l"))
print("\n=== 整理后的结构 ===")
print(run("cd ~/hades && find . -type f | sort | sed 's/^/  /'"))
c.close()
