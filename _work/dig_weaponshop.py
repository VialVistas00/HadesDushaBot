import os
import re
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT2 = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

# 1) 看 WeaponShopData.lua 前 80 行
p = os.path.join(SD2, "WeaponShopData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")
lines.append(f"=== WeaponShopData.lua 共 {len(alll)} 行，前 70 行 ===")
for i in range(0, min(70, len(alll))):
    lines.append(f"  {i+1}: {alll[i].rstrip()[:150]}")

# 2) 找 StaffAspect 相关
lines.append("")
lines.append("=== 含 StaffAspect 的行 ===")
cnt = 0
for i, l in enumerate(alll):
    if "StaffAspect" in l:
        lines.append(f"  L{i+1}: {l.rstrip()[:150]}")
        cnt += 1
        if cnt > 10:
            break

# 3) 中文文本里搜 BaseStaffAspect2
lines.append("")
lines.append("=== zh-CN 文本里搜 BaseStaffAspect2 ===")
for tf in os.listdir(TXT2):
    if not tf.endswith(".sjson"):
        continue
    p2 = os.path.join(TXT2, tf)
    c = open(p2, encoding="utf-8", errors="ignore").read()
    if "BaseStaffAspect2" in c:
        cl = c.split("\n")
        for i, l in enumerate(cl):
            if "BaseStaffAspect2" in l:
                lines.append(f"  [{tf}] L{i+1}")
                for j in range(i, min(i + 6, len(cl))):
                    lines.append(f"      {cl[j].strip()[:130]}")
                break

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
