import os
import re
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
p = os.path.join(SD2, "RequirementsData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")

TARGETS = [
    "ShrineUnlocked", "AlchemyUnlocked", "ChaosUnlocked", "MailboxUnlocked",
    "CosmeticsShopUnlocked", "TrueFatesQuestUnlocked", "HecateMissing",
    "NearTrueEnding", "ReachedEpilogue", "TrueFatesQuestCanBeCompleted",
]

lines = []
for t in TARGETS:
    # 找定义（行首 tab 缩进的 "Name ="）
    pat = re.compile(r'^\t' + re.escape(t) + r'\s*=\s*$', re.M)
    m = pat.search(src)
    if not m:
        lines.append(f"=== {t}: 未找到定义 ===")
        lines.append("")
        continue
    start_line = src[:m.start()].count("\n")
    lines.append(f"=== {t}  (L{start_line+1}) ===")
    for i in range(start_line, min(start_line + 32, len(alll))):
        lines.append(f"  {i+1}: {alll[i].rstrip()}")
        if i > start_line + 2 and alll[i].strip() == "},":
            break
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
