import io
import sys
import re
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "TraitData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

# 统计：TraitData 里有多少个带 RarityBonus / 数值字段的条目
patterns = {
    "RarityBonus": 0,
    "Cost =": 0,
    "RemainingUses": 0,
    "Multiplier": 0,
    "Value =": 0,
}
for k in patterns:
    patterns[k] = c.count(k)

print("=== TraitData.lua 数值字段统计 ===")
for k, v in patterns.items():
    print("  %s: %d 处" % (k, v))

# 找 RarityBonus 的所有条目
print()
print("=== 所有带 RarityBonus 的 Trait ===")
entries = []
cur = None
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m:
        cur = (m.group(1), i)
    if "RarityBonus" in l and cur:
        # 取后续 10 行找数值
        seg = "\n".join(lines[cur[1]: cur[1] + 14])
        rb = re.search(r"RarityBonus\s*=\s*\{([^}]*)\}", seg, re.S)
        if rb:
            vals = re.sub(r"\s+", " ", rb.group(1)).strip()
            entries.append((cur[0], cur[1] + 1, vals))

for name, ln, vals in entries[:20]:
    print("  %s (L%d): %s" % (name, ln, vals[:100]))
print("  合计 %d 个" % len(entries))

# 看配方库里有没有这些
print()
print("=== 配方库里收录了哪些 Trait 数值 ===")
import json
LIB = r"D:\hades-kb\index\recipe_lib.json"
lib = json.loads(open(LIB, encoding="utf-8").read())
h1 = lib.get("hades1", {})
hit = [n for n, _, _ in entries if n in h1]
print("  命中 %d / %d" % (len(hit), len(entries)))
for n in entries[:10]:
    print("    %s -> %s" % (n[0], "有" if n[0] in h1 else "缺"))
