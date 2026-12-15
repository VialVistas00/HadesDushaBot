import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
TXT1 = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"

# 1) 稀有度档位在 TraitData 里到底长什么样
print("=== TraitData.lua 里 RarityLevels 的用法 ===")
p = os.path.join(SD1, "TraitData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")
cnt = 0
for i, l in enumerate(lines):
    if "RarityLevels" in l:
        print("  L%d: %s" % (i + 1, l.strip()[:140]))
        cnt += 1
        if cnt > 12:
            break

# 2) 找一个具体祝福，看它的 RarityLevels 里有没有数值
print("\n\n=== 示例：某个祝福的 RarityLevels 结构 ===")
for i, l in enumerate(lines):
    if re.match(r"^\tRarityLevels\s*=\s*$", l.strip()) or (l.strip().startswith("RarityLevels")):
        for j in range(i, min(i + 30, len(lines))):
            print("  %d: %s" % (j + 1, lines[j].rstrip()[:145]))
        break

# 3) 中文文本里的稀有度描述
print("\n\n=== 中文文本里 Rare/Epic 的描述 ===")
for fn in ("HelpText.zh-CN.sjson", "MiscText.zh-CN.sjson"):
    fp = os.path.join(TXT1, fn)
    if not os.path.isfile(fp):
        continue
    cc = open(fp, encoding="utf-8", errors="ignore").read()
    for kw in ('"Rare"', '"Epic"', '"Heroic"', '"Legendary"', "RarityRare", "RarityEpic"):
        for m in re.finditer(re.escape(kw), cc):
            seg = cc[max(0, m.start() - 120): m.start() + 200]
            if "DisplayName" in seg or "Description" in seg:
                print("  [%s] ...%s..." % (fn, seg.replace("\n", " ")[:260]))
                break
