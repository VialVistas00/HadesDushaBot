import os
import re
import json
import base64

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
TXT = os.path.join(RAW1, "Game", "Text", "zh-CN")

lines = []

lines.append("=== zh-CN 文本文件清单 ===")
if os.path.isdir(TXT):
    for fn in sorted(os.listdir(TXT)):
        p = os.path.join(TXT, fn)
        lines.append(f"  {fn}  {os.path.getsize(p)}B")
else:
    lines.append("  目录不存在")

# 找包含 ShieldBaseUpgradeTrait 等形态 Id 的文件
lines.append("")
lines.append("=== 哪个文件含形态 Id ===")
targets = ["ShieldLoadAmmoTrait", "SpearSpinTravel", "BowBondTrait", "FistDetonateTrait"]
if os.path.isdir(TXT):
    for fn in os.listdir(TXT):
        if not fn.endswith(".sjson"):
            continue
        p = os.path.join(fn if os.path.isabs(fn) else os.path.join(TXT, fn))
        p = os.path.join(TXT, fn)
        txt = open(p, encoding="utf-8", errors="ignore").read()
        hit = [t for t in targets if t in txt]
        if hit:
            lines.append(f"  {fn}: 命中 {len(hit)} 个 {hit}")

# 直接搜整个 zh-CN 目录里形态 Id 对应的中文 DisplayName
lines.append("")
lines.append("=== 形态中文名（从 sjson 提取）===")
allfiles = []
if os.path.isdir(TXT):
    for fn in os.listdir(TXT):
        if fn.endswith(".sjson"):
            allfiles.append(os.path.join(TXT, fn))

for trait in targets + ["SwordConsecrationTrait", "GunLoadedGrenadeTrait"]:
    found = False
    for p in allfiles:
        txt = open(p, encoding="utf-8", errors="ignore").read()
        idx = txt.find('Id = "%s"' % trait)
        if idx < 0:
            idx = txt.find(trait)
            if idx < 0:
                continue
        # 取该条目附近的 DisplayName
        seg = txt[idx: idx + 1200]
        m = re.search(r'DisplayName\s*=\s*"([^"]+)"', seg)
        if m:
            lines.append(f"  {trait} -> {m.group(1)}   ({os.path.basename(p)})")
            found = True
            break
    if not found:
        lines.append(f"  {trait} -> (未找到中文名)")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
