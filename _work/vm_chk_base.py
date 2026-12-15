import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"D:\hades-kb\eval\baseline.json"
print("baseline.json 存在:", os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else "")
import subprocess
r = subprocess.run(["powershell","-NoProfile","-Command",
  "Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | ForEach-Object { $_.ProcessId.ToString() + ' ' + $_.CommandLine }"],
  capture_output=True, text=True, encoding="utf-8", errors="replace")
for l in (r.stdout or "").splitlines():
    if "run_baseline" in l:
        print("running:", l[:120])
