import os
import base64

KB = r"D:\hades-kb"
SD = os.path.join(KB, "raw", "hades1", "Scripts")
p = os.path.join(SD, "DeathLoopData.lua")
lines_src = open(p, encoding="utf-8", errors="ignore").read().split("\n")

def dump(start, end, label):
    out = [f"=== {label}  L{start}-{end} ==="]
    for i in range(start - 1, min(end, len(lines_src))):
        out.append(f"  {i+1}: {lines_src[i]}")
    out.append("")
    return out

lines = []
lines += dump(3240, 3320, "Megaera 选择事件 1")
lines += dump(3380, 3440, "Megaera 选择事件 2")
lines += dump(3460, 3560, "Thanatos 选择事件 1")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
