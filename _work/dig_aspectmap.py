import os
import re
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT2 = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

p = os.path.join(SD2, "WeaponShopData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")

lines.append("=== BaseStaffAspect2 完整定义 L960-1000 ===")
for i in range(959, min(1001, len(alll))):
    lines.append(f"  {i+1}: {alll[i].rstrip()}")

# 找出所有 *Aspect[0-9] 条目的 TraitUpgrade
lines.append("")
lines.append("=== 所有 Aspect 数字条目的 TraitUpgrade ===")
pat = re.compile(r'^\t(\w*Aspect\d+)\s*=\s*$', re.M)
for m in pat.finditer(src):
    name = m.group(1)
    s = src[:m.start()].count("\n")
    seg = "\n".join(alll[s:s+15])
    tu = re.search(r'TraitUpgrade\s*=\s*"([^"]+)"', seg)
    lines.append(f"  {name} -> TraitUpgrade={tu.group(1) if tu else '?'}")

# 找 TraitText 里对应的中文
lines.append("")
lines.append("=== TraitText.zh-CN 里形态相关 DisplayName ===")
p2 = os.path.join(TXT2, "TraitText.zh-CN.sjson")
txt = open(p2, encoding="utf-8", errors="ignore").read()
alll2 = txt.split("\n")
cnt = 0
for i, l in enumerate(alll2):
    if re.search(r'Id\s*=\s*"\w*Aspect', l):
        for j in range(i, min(i + 4, len(alll2))):
            if "DisplayName" in alll2[j]:
                lines.append(f"  {l.strip()[:60]} -> {alll2[j].strip()[:80]}")
                cnt += 1
                break
    if cnt > 25:
        break

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
