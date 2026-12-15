import io
import sys
import os
import re
import json
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "TraitData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

# 解析所有 RarityLevels 块，统计倍率分布
results = []

for i, l in enumerate(lines):
    m = re.match(r"^(\t*)RarityLevels\s*=\s*$", l) or re.match(r"^(\t*)RarityLevels\s*=\s*\{", l)
    if not m:
        continue
    base_indent = len(m.group(1))
    # 向上找 Trait 名
    trait = None
    for k in range(i, max(0, i - 40), -1):
        mm = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", lines[k])
        if mm and (len(lines[k]) - len(lines[k].lstrip("\t"))) == base_indent - 1:
            trait = mm.group(1)
            break
    # 向下配平取块
    depth = 0
    j = i
    while j < len(lines):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > i:
            break
        j += 1
    seg = "\n".join(lines[i: j + 1])

    tiers = {}
    for tier in ("Common", "Rare", "Epic", "Heroic", "Legendary"):
        tm = re.search(
            tier + r"\s*=\s*\{([^}]*)\}", seg
        )
        if tm:
            inner = tm.group(1)
            mn = re.search(r"MinMultiplier\s*=\s*([\d.]+)", inner)
            mx = re.search(r"MaxMultiplier\s*=\s*([\d.]+)", inner)
            tiers[tier] = (
                float(mn.group(1)) if mn else None,
                float(mx.group(1)) if mx else None,
            )
    if tiers:
        results.append({"trait": trait, "line": i + 1, "tiers": tiers})

print("=== 共找到 %d 个 RarityLevels 块 ===" % len(results))

# 统计每组倍率的出现次数
sig = defaultdict(list)
for r in results:
    s = tuple((t, r["tiers"][t]) for t in ("Common", "Rare", "Epic", "Heroic") if t in r["tiers"])
    sig[s].append(r["trait"])

print("\n=== 倍率组合分布（按出现次数）===")
for s, traits in sorted(sig.items(), key=lambda x: -len(x[1])):
    print("\n%d 个祝福用这组:" % len(traits))
    for t, (mn, mx) in s:
        print("   %-8s Min=%s Max=%s" % (t, mn, mx))
    print("   示例:", ", ".join(str(x) for x in traits[:5]))

print("\n\n=== 是否存在一个「通用」倍率？===")
默认 = tuple([("Common", (1.0, 1.0)), ("Rare", (1.3, 1.5)),
             ("Epic", (1.8, 2.0)), ("Heroic", (2.3, 2.5))])
n_default = sum(1 for r in results
                if all(r["tiers"].get(t) == v for t, v in 默认))
print("  与首块 (1.0/1.3-1.5/1.8-2.0/2.3-2.5) 完全一致的: %d / %d" % (n_default, len(results)))
