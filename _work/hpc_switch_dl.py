import sys, time, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_dl_modelscope.sh"), "/home/cyp/hpc_dl_modelscope.sh")
sftp.chmod("/home/cyp/hpc_dl_modelscope.sh", 0o755)
sftp.close()
run("cd ~ && (setsid bash hpc_dl_modelscope.sh > /dev/null 2>&1 < /dev/null &) ; sleep 1; echo started")
print("已切换到 ModelScope")
time.sleep(40)
print("--- 日志 ---")
print(run("tail -5 ~/hades_dl2.log")[:600])

def size():
    return run("du -sm ~/models/Qwen2.5-7B-Instruct 2>/dev/null | cut -f1") or "0"
a = int(size() or 0); time.sleep(30); b = int(size() or 0)
print("\nModelScope 速度: %d → %d MB  = %.2f MB/s" % (a, b, max(0,(b-a))/30))
c.close()
