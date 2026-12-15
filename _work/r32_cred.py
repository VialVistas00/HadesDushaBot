import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\HPCT\.dsh\.credentials.yaml"
t = open(p, encoding="utf-8", errors="replace").read()
print("=== 结构（值脱敏）===")
for line in t.split("\n"):
    if not line.strip():
        continue
    m = re.match(r"^(\s*)([\w.\-]+):\s*(.*)$", line)
    if m:
        v = m.group(3)
        if len(v) > 12:
            v = v[:6] + "…" + v[-4:]
        print(f"{m.group(1)}{m.group(2)}: {v}")
    else:
        print("  <raw>", line[:60])
