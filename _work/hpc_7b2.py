import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
# 等 60 秒再看一次，给一个更稳的速度估计
a = int(run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1") or 0)
time.sleep(60)
b = int(run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1") or 0)
sp = (b-a)/60.0
print("1 分钟后: %d MB (%.1f%% of 15600)" % (b, b*100/15600))
print("平均速度: %.2f MB/s" % sp)
if sp > 0:
    print("剩余 %d MB，还需 %.0f 分钟" % (15600-b, (15600-b)/sp/60))
c.close()
