import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("队列:", run("squeue -u $USER -h -o '%i %T'") or "(空，556 已停)")
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "vm_labelcheck.py"), "/home/cyp/hades/train/labelcheck.py")
sftp.close()
print("\n=== labels 检查 ===")
print(run("cd ~ && source ~/.venv-hades/bin/activate && python hades/train/labelcheck.py 2>&1 | grep -v Warning | tail -14"))
c.close()
