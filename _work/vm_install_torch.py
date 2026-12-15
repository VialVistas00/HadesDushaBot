import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=2400):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
PY = r"D:\venvs\hades-infer\Scripts\python.exe"
print("=== 装 torch cu124（约 2.5G，5MB/s，需 8-10 分钟）===", flush=True)
t0 = time.time()
out = run(PY + " -m pip install torch --index-url https://download.pytorch.org/whl/cu124 2>&1", t=2400)
print(out[-1200:])
print("  耗时 %.1f 分钟" % ((time.time()-t0)/60))
print("\n=== 验证 ===")
print(run(PY + " -c \"import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available());print('dev',torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-');print('vram',round(torch.cuda.get_device_properties(0).total_memory/2**30,1) if torch.cuda.is_available() else 0)\"", t=120))
c.close()
