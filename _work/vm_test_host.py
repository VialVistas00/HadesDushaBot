import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(x, t=90):
    _, o, e = c.exec_command(x, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 虚拟机到宿主各端口 ===")
print(run('powershell -NoProfile -Command "foreach($p in 22,9446,8899,80){ $r = Test-NetConnection -ComputerName 192.168.122.1 -Port $p -InformationLevel Quiet -WarningAction SilentlyContinue; \'port \' + $p + \': \' + $r }"', t=120))
print("\n=== 虚拟机能否直接 HTTP 到宿主的模型服务（8899）===")
print(run('powershell -NoProfile -Command "try { (Invoke-WebRequest -Uri http://192.168.122.1:8899/Qwen2.5-7B-Instruct/config.json -TimeoutSec 8 -UseBasicParsing).StatusCode } catch { \'fail: \' + $_.Exception.Message.Substring(0,[Math]::Min(60,$_.Exception.Message.Length)) }"'))
c.close()
