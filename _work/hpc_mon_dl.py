import sys, time, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=45):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_train.sbatch"), "/home/cyp/hades_train.sbatch")
sftp.close()
print("训练脚本已更新")
for i in range(6):
    time.sleep(60)
    s7 = run("du -sm ~/models/Qwen2.5-7B-Instruct 2>/dev/null | cut -f1") or "0"
    s3 = run("du -sm ~/models/Qwen2.5-3B-Instruct 2>/dev/null | cut -f1") or "0"
    q = run("squeue -u $USER -h -o '%T' 2>/dev/null") or "(空)"
    print("[%2dmin] 7B=%sMB 3B=%sMB 队列=%s" % ((i+1)*1, s7, s3, q))
c.close()
