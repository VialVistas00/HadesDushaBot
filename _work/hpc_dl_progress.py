import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("--- pip 临时下载量 ---")
print(run("du -sh /tmp/pip-* 2>/dev/null | tail -3; find /tmp -name '*.whl' -o -name '*.tmp' 2>/dev/null | head -3"))
print("--- 网络计数（10s 内变化）---")
a = run("cat /proc/net/dev | awk '/eth|ens|eno/{print $1, $2}'")
import time; time.sleep(10)
b = run("cat /proc/net/dev | awk '/eth|ens|eno/{print $1, $2}'")
print(" before:", a[:120]); print(" after :", b[:120])
print("--- 浙大是否有 pytorch wheel ---")
print(run("curl -s -o /dev/null -w '%{http_code}' --max-time 8 https://mirrors.zju.edu.cn/pytorch/whl/cu121/torch/"))
c.close()
