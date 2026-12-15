import os
import re
import base64

KB = r"D:\hades-kb"
TXT = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
p = os.path.join(TXT, "HelpText.zh-CN.sjson")
txt = open(p, encoding="utf-8", errors="ignore").read()

lines = []
for w in ["斯第格思", "瓦拉塔", "埃癸斯", "科罗纳赫特", "玛尔封", "伊格瑞菲"]:
    idx = txt.find(w)
    if idx < 0:
        continue
    # 取所在条目的 Id 与 DisplayName
    start = txt.rfind("Id = ", 0, idx)
    if start < 0:
        start = max(0, idx - 600)
    seg = txt[start: idx + 400]
    idm = re.search(r'Id\s*=\s*"([^"]+)"', seg)
    dnm = re.findall(r'(?:DisplayName|Description)\s*=\s*"([^"]+)"', seg)
    lines.append(f"=== {w} ===")
    lines.append(f"  Id: {idm.group(1) if idm else '?'}")
    for i, d in enumerate(dnm[:3], 1):
        lines.append(f"  Text{i}: {d[:160]}")
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
