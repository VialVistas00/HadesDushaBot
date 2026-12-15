import os
import re
import base64

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

lines = []

# 1) DefaultAchievement 定义在哪里
for fn in os.listdir(SD1):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "DefaultAchievement" in c and "=" in c:
        m = re.search(r'^\tDefaultAchievement\s*=\s*$', c, re.M)
        if m:
            s = c[:m.start()].count("\n")
            cl = c.split("\n")
            lines.append(f"=== {fn} DefaultAchievement (L{s+1}) ===")
            depth = 0
            for i in range(s, min(s + 20, len(cl))):
                lines.append(f"  {cl[i].rstrip()[:140]}")
                depth += cl[i].count("{") - cl[i].count("}")
                if i > s + 2 and depth <= 0:
                    break
            lines.append("")

# 2) MetaUpgradeData 里 HealthMetaUpgrade 的完整字段（找 Name / DisplayName 引用）
p = os.path.join(SD1, "MetaUpgradeData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
m = re.search(r'^\tHealthMetaUpgrade\s*=\s*$', c, re.M)
if m:
    s = c[:m.start()].count("\n")
    cl = c.split("\n")
    lines.append("=== HealthMetaUpgrade 完整定义 ===")
    depth = 0
    for i in range(s, min(s + 30, len(cl))):
        lines.append(f"  {cl[i].rstrip()[:140]}")
        depth += cl[i].count("{") - cl[i].count("}")
        if i > s + 2 and depth <= 0:
            break

# 3) 搜 HealthMetaUpgrade 在中文文本里作为子串出现
lines.append("")
lines.append("=== 中文文本里含 HealthMetaUpgrade 的行 ===")
for fn in os.listdir(TXT1):
    if not fn.endswith(".sjson"):
        continue
    p2 = os.path.join(TXT1, fn)
    c2 = open(p2, encoding="utf-8", errors="ignore").read()
    if "HealthMetaUpgrade" in c2:
        cl2 = c2.split("\n")
        for i, l in enumerate(cl2):
            if "HealthMetaUpgrade" in l:
                lines.append(f"  [{fn}] L{i+1}: {l.strip()[:120]}")
                for j in range(i+1, min(i+4, len(cl2))):
                    lines.append(f"      {cl2[j].strip()[:120]}")
                break
        break

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
