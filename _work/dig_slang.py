import os
import re
import base64

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
RAW2 = os.path.join(KB, "raw", "hades2")

lines = []

# 在 zh-CN 文本里搜这些玩家叫法
TERMS = ["灰飞烟灭", "虚空", "宝扇", "黑魂", "烟消云散"]

files = []
for base in (RAW1, RAW2):
    t = os.path.join(base, "Game", "Text", "zh-CN")
    if os.path.isdir(t):
        for fn in os.listdir(t):
            if fn.endswith(".sjson"):
                files.append((base, os.path.join(t, fn)))

lines.append(f"扫描 {len(files)} 个 zh-CN 文本文件")
lines.append("")

for term in TERMS:
    lines.append(f"=== {term} ===")
    hit_any = False
    for base, p in files:
        txt = open(p, encoding="utf-8", errors="ignore").read()
        idx = 0
        cnt = 0
        while cnt < 3:
            i = txt.find(term, idx)
            if i < 0:
                break
            hit_any = True
            # 找所在条目的 Id
            s = txt.rfind('Id = "', 0, i)
            if s >= 0:
                e = txt.find('"', s + 6)
                tid = txt[s + 6:e]
                seg = txt[max(0, i - 120): i + 200].replace("\n", " ")
                gname = "hades1" if "hades1" in base else "hades2"
                lines.append(f"  [{gname}] Id={tid}")
                lines.append(f"        ...{seg}...")
            idx = i + len(term)
            cnt += 1
    if not hit_any:
        lines.append("  (无命中)")
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
