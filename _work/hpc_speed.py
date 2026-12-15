import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

def dl_size():
    return run("du -sm ~/.cache/huggingface/hub 2>/dev/null | cut -f1") or "0"

a = int(dl_size() or 0); time.sleep(30); b = int(dl_size() or 0)
print("模型缓存: %d MB → %d MB  速度 %.2f MB/s" % (a, b, (b-a)/30))
print("修版本进度:", run("tail -2 ~/hades_fix.log")[:200])
c.close()
