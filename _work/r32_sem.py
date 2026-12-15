import os, io, sys, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

p = r"C:\qq-bridge\config.example.json"
t = open(p, encoding="utf-8", errors="replace").read()
i = t.find('"dsh"')
print("=== config.example.json dsh 段 ===")
print(t[i-60:i+900] if i > 0 else "未找到")

print()
print("=== bridge.js 里 provider / model 的用法 ===")
src = r"C:\qq-bridge\src\bridge.js"
lines = open(src, encoding="utf-8", errors="replace").read().split("\n")
for i, l in enumerate(lines, 1):
    if re.search(r"\.provider|\.model|agent-default|defaultModel", l):
        print(f"  {i}: {l.strip()[:150]}")
