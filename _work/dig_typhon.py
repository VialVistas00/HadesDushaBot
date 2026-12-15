import os
import re
import base64

KB = r"D:\hades-kb"
SD = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

# 1) 搜“地表”相关的中文文本，找解锁提示
p = os.path.join(TXT, "HelpText.zh-CN.sjson")
txt = open(p, encoding="utf-8", errors="ignore").read()
alllines = txt.split("\n")
lines.append("=== HelpText 里「地表」相关条目 ===")
cnt = 0
for i, l in enumerate(alllines, 1):
    if "地表" in l:
        # 找附近 Id
        start = max(0, i - 12)
        seg = "\n".join(alllines[start:i])
        m = list(re.finditer(r'Id\s*=\s*"([^"]+)"', seg))
        tid = m[-1].group(1) if m else "?"
        lines.append(f"  L{i} [{tid}]: {l.strip()[:150]}")
        cnt += 1
        if cnt > 20:
            break

lines.append("")
lines.append("=== 搜 TyphonDefeatedWithStormStop 的写入点 ===")
for fn in sorted(os.listdir(SD)):
    if not fn.endswith(".lua"):
        continue
    fp = os.path.join(SD, fn)
    try:
        c = open(fp, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    if "TyphonDefeatedWithStormStop" in c:
        cl = c.split("\n")
        for i, l in enumerate(cl, 1):
            if "TyphonDefeatedWithStormStop" in l:
                lines.append(f"  {fn}:{i}: {l.strip()[:150]}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
