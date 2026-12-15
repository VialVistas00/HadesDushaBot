import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(x, t=60):
    _, o, e = c.exec_command(x, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
def sz():
    r = run('powershell -NoProfile -Command "(Get-Item D:\\venvs\\wheels\\*.whl -EA SilentlyContinue).Length"')
    try: return int(r.strip().split()[0])
    except: return 0
a = sz(); time.sleep(60); b = sz()
print("60 秒: %.0f MB -> %.0f MB  速度 %.2f MB/s" % (a/1048576, b/1048576, (b-a)/1048576))
if b > a:
    left = (2415*1048576 - b) / ((b-a)/60) / 60
    print("剩余 %.0f 分钟" % left)
else:
    print("没增长")
print("\n=== 日志尾 ===")
print(run("type D:\\venvs\\dl_torch.log 2>nul")[-500:])
c.close()
