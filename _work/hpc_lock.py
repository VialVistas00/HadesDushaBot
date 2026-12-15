import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 锁文件 ===")
print(run("ls -la ~/.cache/modelscope/.lock/ 2>/dev/null | head -8; echo '---'; ls ~/.cache/modelscope/.lock/*.lock 2>/dev/null | wc -l"))
print("\n=== 3B 落地文件 ===")
print(run("ls -la ~/models/Qwen2.5-3B-Instruct/ 2>/dev/null | head -12"))
print("\n=== 磁盘紧张程度 ===")
print(run("df -h /home /tmp | tail -2; du -sh ~/.cache/modelscope 2>/dev/null"))
c.close()
