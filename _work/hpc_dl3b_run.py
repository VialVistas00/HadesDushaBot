import sys, time, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_dl3b.sh"), "/home/cyp/hpc_dl3b.sh")
sftp.chmod("/home/cyp/hpc_dl3b.sh", 0o755)
sftp.close()
run("cd ~ && (setsid bash hpc_dl3b.sh > /dev/null 2>&1 < /dev/null &) ; sleep 1; echo started")
print("3B 下载已启动（与 7B 并行）")
for i in range(8):
    time.sleep(60)
    s3 = run("du -sm ~/models/Qwen2.5-3B-Instruct 2>/dev/null | cut -f1") or "0"
    s7 = run("du -sm ~/models/Qwen2.5-7B-Instruct 2>/dev/null | cut -f1") or "0"
    print("[%3dmin] 3B=%sMB  7B=%sMB" % ((i+1), s3, s7))
    if "READY3B" in run("tail -2 ~/hades_dl3.log 2>/dev/null"):
        print("3B 下载完成")
        break
c.close()
