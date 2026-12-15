import os, io, sys, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

print("=== 启动脚本里 DEEPSEEK_API_KEY / PACKYAPI 出现处 ===")
pats = ["DEEPSEEK_API_KEY", "PACKYAPI_API_KEY", "api.deepseek.com", "cf.api.fan"]
roots = [r"C:\qq-bridge", r"C:\Users\HPCT\Desktop", r"C:\Users\HPCT"]
for root in roots:
    if not os.path.isdir(root): continue
    for f in os.listdir(root):
        p = os.path.join(root, f)
        if not os.path.isfile(p): continue
        if not f.lower().endswith((".bat", ".cmd", ".ps1", ".sh", ".json", ".yml", ".yaml", ".env")):
            continue
        if os.path.getsize(p) > 500000: continue
        try:
            t = open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for pat in pats[:2]:
            for m in re.finditer(pat, t):
                ln = t[:m.start()].count("\n") + 1
                line = t.split("\n")[ln-1].strip()
                line = re.sub(r"(sk-[\w-]{6})[\w-]+", r"\1…", line)
                print(f"  {p}:{ln}  {line[:140]}")
                break

print()
print("=== DSH 进程的命令行（看是否带 env）===")
import subprocess
out = subprocess.run(["powershell","-NoProfile","-Command",
  "Get-CimInstance Win32_Process -Filter \"Name='DeepSeek Harness.exe'\" | Select-Object ProcessId,CommandLine | Format-List"],
  capture_output=True, timeout=40)
print((out.stdout or b"").decode("utf-8","replace")[:1500])
