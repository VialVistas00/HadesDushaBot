import os
import re
import base64

KB = r"D:\hades-kb"
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []
TARGETS = ["MixerOBoss", "MixerPBoss", "MixerHBoss", "MixerGBoss",
           "MixerIBoss", "MixerQBoss", "MixerFBoss", "MixerShadow", "PlantFMoly"]

# 在 HelpText 里找这些资源的中文名
p = os.path.join(TXT, "HelpText.zh-CN.sjson")
txt = open(p, encoding="utf-8", errors="ignore").read()
alll = txt.split("\n")

for t in TARGETS:
    found = False
    for i, l in enumerate(alll):
        if re.search(r'Id\s*=\s*"' + re.escape(t) + r'(_Short|_Details)?"', l):
            for j in range(i, min(i + 4, len(alll))):
                if "DisplayName" in alll[j]:
                    nm = alll[j].strip()
                    lines.append(f"  {t} -> {nm[:100]}")
                    found = True
                    break
        if found:
            break
    if not found:
        lines.append(f"  {t} -> (未找到)")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
