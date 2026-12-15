import os
import re
import base64

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

lines = []

# 1) AchievementData.lua 里 AchFoundKeepsakes 的定义
p = os.path.join(SD1, "AchievementData.lua")
if os.path.isfile(p):
    src = open(p, encoding="utf-8", errors="ignore").read()
    alll = src.split("\n")
    for t in ("AchFoundKeepsakes", "AchMaxedAnyAspect"):
        m = re.search(r'^\t' + t + r'\s*=\s*$', src, re.M)
        if m:
            s = src[:m.start()].count("\n")
            lines.append(f"=== AchievementData.lua {t} (L{s+1}) ===")
            depth = 0
            for i in range(s, min(s + 18, len(alll))):
                lines.append(f"  {alll[i].rstrip()[:140]}")
                depth += alll[i].count("{") - alll[i].count("}")
                if i > s + 2 and depth <= 0:
                    break
            lines.append("")
else:
    lines.append("AchievementData.lua 不存在")

# 2) MetaUpgradeData.lua 里 HealthMetaUpgrade
p2 = os.path.join(SD1, "MetaUpgradeData.lua")
if os.path.isfile(p2):
    src2 = open(p2, encoding="utf-8", errors="ignore").read()
    alll2 = src2.split("\n")
    m = re.search(r'^\tHealthMetaUpgrade\s*=\s*$', src2, re.M)
    if m:
        s = src2[:m.start()].count("\n")
        lines.append(f"=== MetaUpgradeData.lua HealthMetaUpgrade (L{s+1}) ===")
        depth = 0
        for i in range(s, min(s + 28, len(alll2))):
            lines.append(f"  {alll2[i].rstrip()[:140]}")
            depth += alll2[i].count("{") - alll2[i].count("}")
            if i > s + 2 and depth <= 0:
                break
        lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
