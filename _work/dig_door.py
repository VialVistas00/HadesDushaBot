import os
import re
import base64

KB = r"D:\hades-kb"
SD = os.path.join(KB, "raw", "hades2", "Scripts")
lines = []

# 1) UseLockedSurfaceRunDoor / UseStartRunDoor2 的定义位置与条件
TARGET = ["UseLockedSurfaceRunDoor", "UseStartRunDoor2", "UseStartRunDoor"]
for fn in sorted(os.listdir(SD)):
    if not fn.endswith(".lua"):
        continue
    fp = os.path.join(SD, fn)
    try:
        c = open(fp, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    for t in TARGET:
        if t in c:
            cl = c.split("\n")
            for i, l in enumerate(cl, 1):
                if t in l:
                    lines.append(f"{fn}:{i}: {l.strip()[:150]}")

lines.append("")
lines.append("=== PresentationBiomeQ.lua L2400-2430（堤丰击败写入）===")
p = os.path.join(SD, "PresentationBiomeQ.lua")
src = open(p, encoding="utf-8", errors="ignore").read().split("\n")
for i in range(2399, min(2431, len(src))):
    lines.append(f"  {i+1}: {src[i].rstrip()}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
