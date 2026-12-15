import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(x, t=300):
    _, o, e = c.exec_command(x, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 当前 gguf 版本 ===")
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe -m pip show gguf 2>nul | findstr /i "Version"'))
print("\n=== 升级 gguf ===")
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe -m pip install -q -U gguf -i https://mirrors.zju.edu.cn/pypi/web/simple 2>&1', t=300)[-400:])
print("\n=== 升级后 ===")
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe -m pip show gguf 2>nul | findstr /i "Version"'))
print("\n=== 检查 MODEL_TENSOR 有没有 ATTN_QKV_GATE ===")
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe -c "from gguf.constants import MODEL_TENSOR as M; print(\'OK\' if hasattr(M,\'ATTN_QKV_GATE\') else \'STILL MISSING\')" 2>&1')[:300])
c.close()
