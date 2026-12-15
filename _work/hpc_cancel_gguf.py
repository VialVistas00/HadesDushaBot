import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
# 取消 GGUF 转换（24G 显存不需要了，省磁盘）
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 取消 GGUF 转换 ===")
print(run("scancel 560 2>&1; sleep 2; squeue -u $USER -h -o '%T' || echo '队列空'"))
print("\n=== 宿主侧 libvirt 网桥 IP（虚拟机要连它）===")
print(run("ip -4 addr show | grep -E 'inet 192.168.122|inet 10\\.' | head -5"))
print("\n=== 宿主到虚拟机的连通性 ===")
print(run("ping -c 2 -W 2 192.168.122.129 2>&1 | tail -3"))
print("\n=== 模型目录 ===")
print(run("du -sh ~/models/Qwen2.5-7B-Instruct; ls ~/models/Qwen2.5-7B-Instruct | head -6"))
c.close()
