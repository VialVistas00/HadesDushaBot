import os
import base64

KB = r"D:\hades-kb"
SD = os.path.join(KB, "raw", "hades2", "Scripts")
p = os.path.join(SD, "DeathLoopData.lua")
src = open(p, encoding="utf-8", errors="ignore").read().split("\n")

lines = []
def dump(a, b, label):
    lines.append(f"=== {label}  L{a}-{b} ===")
    for i in range(a - 1, min(b, len(src))):
        lines.append(f"  {i+1}: {src[i].rstrip()}")
    lines.append("")

dump(6860, 6980, "三个门 UseText")
dump(7020, 7080, "第三门")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
