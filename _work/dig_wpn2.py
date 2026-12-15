import os
import re
import base64

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
TXT = os.path.join(RAW1, "Game", "Text", "zh-CN")

lines = []

# 武器本体名：查 WeaponData / 或 sjson 里的武器 Id
cands = ["Stygius", "Varatha", "Aegis", "Coronacht", "Malphon", "Exagryph",
         "StygianBlade", "EternalSpear", "ShieldOfChaos", "HeartSeekingBow",
         "TwinFists", "AdamantRail"]

for fn in os.listdir(TXT):
    if not fn.endswith(".sjson"):
        continue
    p = os.path.join(TXT, fn)
    txt = open(p, encoding="utf-8", errors="ignore").read()
    hits = [c for c in cands if c in txt]
    if hits:
        lines.append(f"[{fn}] 含 {len(hits)}: {hits[:6]}")

lines.append("")
lines.append("=== 逐个武器 Id 的 DisplayName ===")
files = [os.path.join(TXT, f) for f in os.listdir(TXT) if f.endswith(".sjson")]
for w in cands:
    done = False
    for p in files:
        txt = open(p, encoding="utf-8", errors="ignore").read()
        m = re.search(r'Id\s*=\s*"%s"' % re.escape(w), txt)
        if not m:
            continue
        seg = txt[m.end(): m.end() + 900]
        dn = re.search(r'DisplayName\s*=\s*"([^"]+)"', seg)
        if dn:
            lines.append(f"  {w} -> {dn.group(1)}   ({os.path.basename(p)})")
            done = True
            break
    if not done:
        lines.append(f"  {w} -> (未找到)")

# 武器中文名：搜 "埃癸斯" "瓦拉塔" 等
lines.append("")
lines.append("=== 搜中文武器名 ===")
cn_weapons = ["埃癸斯", "瓦拉塔", "斯第格思", "斯堤克斯之剑", "科罗纳赫特", "玛尔封", "伊格瑞菲", "永恒之矛", "混沌之盾", "月石之弓", "双拳", "亚当之炮"]
p = os.path.join(TXT, "HelpText.zh-CN.sjson")
txt = open(p, encoding="utf-8", errors="ignore").read()
for w in cn_weapons:
    if w in txt:
        idx = txt.find(w)
        lines.append(f"  [有] {w}  (首次出现位置 {idx})")
    else:
        lines.append(f"  [无] {w}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
