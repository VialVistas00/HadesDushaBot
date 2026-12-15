import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_http.sbatch"), "/home/cyp/hades/sbatch/hades_http.sbatch")
sftp.close()
print("提交:", run("cd ~ && sbatch hades/sbatch/hades_http.sbatch 2>&1"))
time.sleep(15)
print(run("squeue -u $USER -o '%.8i %.12j %.8T'"))
print("\n=== 自测 ===")
print(run("curl -s -o /dev/null -w '%{http_code} %{size_download}B in %{time_total}s' --max-time 10 http://192.168.122.1:8899/Qwen2.5-7B-Instruct/config.json"))
print(run("cat ~/hades/train/http-*.log 2>/dev/null | tail -4"))
c.close()
