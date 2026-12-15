import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 本轮请求耗时（GPU 版）===")
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\' | Select-Object -Last 6"'))
print("\n=== 服务启动信息（device 判断）===")
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'device|ready|中文名\' | Select-Object -First 6"'))
print("\n=== GPU 状态 ===")
print(run('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'))
c.close()
