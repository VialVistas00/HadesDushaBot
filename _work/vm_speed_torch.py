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
a = sp(); time.sleep(45); b = sp()
print("site-packages: %d MB -> %d MB  (+%d MB / 45s = %.2f MB/s)" % (a, b, b-a, (b-a)/45))
if b-a <= 0:
    print("  没有增长——可能卡在网络上")
    print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -match \'pip\' } | ForEach-Object { \'pid \' + $_.ProcessId + \' cpu \' + [math]::Round($_.UserModeTime/10000000,1) + \'s\' }"'))
c.close()
