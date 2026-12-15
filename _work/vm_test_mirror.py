import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 停掉卡住的 pip ===")
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -match \'pip install torch\' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -EA SilentlyContinue; \'killed \' + $_.ProcessId }"'))
print("\n=== 测国内镜像有没有这个 wheel ===")
for name, url in [
    ("清华", "https://mirrors.tuna.tsinghua.edu.cn/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp313-cp313-win_amd64.whl"),
    ("阿里", "https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp313-cp313-win_amd64.whl"),
]:
    r = run('curl -s -o NUL -w "%%{http_code} %%{size_download}B %%{speed_download}B/s" --max-time 25 -r 0-52428799 "' + url + '"', t=60)
    print("  %s: %s" % (name, r))
c.close()
