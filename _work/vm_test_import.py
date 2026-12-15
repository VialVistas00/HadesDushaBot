import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(x, t=180):
    _, o, e = c.exec_command(x, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 测 import（只看能不能过）===")
print(run('cd /d D:\\models\\gguf && C:\\Users\\HPCT\\tools\\python\\python.exe -c "import convert_hf_to_gguf; print(\'import OK\')" 2>&1', t=180)[:1500])
print("\n=== conversion 目录内容 ===")
print(run('dir D:\\models\\gguf\\conversion /b 2>nul'))
c.close()
