import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
def sp():
    r = run('powershell -NoProfile -Command "$s=(Get-ChildItem D:\\venvs\\hades-infer\\Lib\\site-packages -Recurse -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum; [math]::Round($s/1MB,0)"')
    try: return int(r.strip())
    except: return 0
prev = sp()
print("起始 site-packages: %d MB" % prev)
for i in range(30):
    time.sleep(60)
    cur = sp()
    delta = cur - prev
    log = run("type D:\\venvs\\torch.log 2>nul")
    tail = [l for l in log.splitlines() if l.strip()][-1][:90] if log.strip() else ""
    print("[%2dm] %4d MB (+%d)  %s" % (i+1, cur, delta, tail))
    prev = cur
    if "READY" in log:
        print("\n=== 完成 ===")
        print(log[-900:])
        break
c.close()
