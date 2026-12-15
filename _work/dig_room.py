import os
import re
import base64

KB = r"D:\hades-kb"
RAW2 = os.path.join(KB, "raw", "hades2")
RAW1 = os.path.join(KB, "raw", "hades1")

lines = []

# 1) hades2 有哪些 RoomData 文件 + 各自的 Biome 名
lines.append("=== hades2 RoomData 系列 ===")
sd = os.path.join(RAW2, "Scripts")
if os.path.isdir(sd):
    for fn in sorted(os.listdir(sd)):
        if fn.startswith("RoomData") and fn.endswith(".lua"):
            p = os.path.join(sd, fn)
            lines.append(f"  {fn}  {os.path.getsize(p)}B")

# 2) 抽取 Biome 常量定义（BiomeData.lua 或类似）
lines.append("")
lines.append("=== 找 Biome 定义文件 ===")
for fn in sorted(os.listdir(sd)):
    if "Biome" in fn or "Region" in fn:
        lines.append(f"  {fn}  {os.path.getsize(os.path.join(sd, fn))}B")

# 3) 看 RoomData 里 Name / Biome 字段样例
lines.append("")
lines.append("=== RoomData.lua 前 60 行 ===")
p = os.path.join(sd, "RoomData.lua")
if os.path.isfile(p):
    txt = open(p, encoding="utf-8", errors="ignore").read().split("\n")
    for i, l in enumerate(txt[:60], 1):
        lines.append(f"  {i}: {l[:140]}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
