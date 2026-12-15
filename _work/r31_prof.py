import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
t = open(p, encoding="utf-8", errors="replace").read()
print("profile 大小", len(t))
for m in re.finditer(r"preset-(\w[\w-]*)", t):
    ln = t[:m.start()].count("\n") + 1
    print(f"  {ln}: {t.split(chr(10))[ln-1].strip()[:120]}")
print()
print("=== 含 agent-preset 的行 ===")
lines = t.split("\n")
for i, l in enumerate(lines, 1):
    if "agent-preset" in l or "qq-tool-restrict" in l or "permission-presets" in l:
        print(f"  {i}: {l.strip()[:140]}")
print()
print("=== 是否含 hades-qa / qq-chat 字样 ===")
for k in ("hades-qa", "qq-chat", "preset-qq", "preset-hades"):
    print(f"  {k}: {t.count(k)}")
