import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
# 打包 v3 adapter（去掉 checkpoint 省空间）
print(run("cd ~/hades/train/out/hades-lora-v3 && tar -czf /tmp/v3_adapter.tgz --exclude=checkpoint-* . && ls -lh /tmp/v3_adapter.tgz | awk '{print $5}'"))
sftp = c.open_sftp()
os.makedirs(r"D:\models\hades-lora-v3", exist_ok=True)
sftp.get("/tmp/v3_adapter.tgz", r"D:\models\v3_adapter.tgz")
sftp.close()
print("已下载:", round(os.path.getsize(r"D:\models\v3_adapter.tgz")/1048576,1), "MB")
c.close()
