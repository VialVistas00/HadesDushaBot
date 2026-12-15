import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
PY = r"D:\venvs\hades-infer\Scripts\python.exe"
print("=== 前台装 torch（最长等 40 分钟）===", flush=True)
t0 = time.time()
_, out, err = c.exec_command(
    PY + " -m pip install torch --index-url https://download.pytorch.org/whl/cu124 "
         "--progress-bar off 2>&1", timeout=2400)
# 边读边打印
ch = out.channel
buf = ""
last = time.time()
while True:
    if ch.recv_ready():
        buf += ch.recv(4096).decode("utf-8", "replace")
        while "\n" in buf:
            line, buf = buf.split("\n", 1)
            line = line.strip()
            if line and ("Downloading" in line or "Collecting" in line or "Installing" in line
                         or "Successfully" in line or "ERROR" in line or "error" in line):
                print("  " + line[:130], flush=True)
    if ch.exit_status_ready() and not ch.recv_ready():
        break
    if time.time() - t0 > 2300:
        print("  (超时)", flush=True); break
    time.sleep(1)
print("\n耗时 %.1f 分钟" % ((time.time()-t0)/60), flush=True)
c.close()
