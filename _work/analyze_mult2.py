import io
import sys
import os
import re
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "TraitData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

# 先找 InheritFrom 链，把 None 的补上
INHERIT = {}
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m:
        name = m.group(1)
        for k in range(i, min(i + 8, len(lines))):
            im = re.search(r'InheritFrom\s*=\s*\{\s*"([^"]+)"', lines[k])
            if im:
                INHERIT[name] = im.group(1)
                break

results = []
for i, l in enumerate(lines):
    if not re.match(r"^(\t*)RarityLevels\s*=", l):
        continue
    base_indent = len(l) - len(l.lstrip("\t"))
    trait = None
    for k in range(i, max(0, i - 60), -1):
        mm = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", lines[k])
        if mm and (len(lines[k]) - len(lines[k].lstrip("\t"))) == base_indent - 1:
            trait = mm.group(1)
            break
    depth = 0
    j = i
    while j < len(lines):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > i:
            break
        j += 1
    seg = "\n".join(lines[i: j + 1])
    tiers = {}
    for tier in ("Common", "Rare", "Epic", "Heroic"):
        tm = re.search(tier + r"\s*=\s*\{([^}]*)\}", seg)
        if tm:
            inner = tm.group(1)
            mn = re.search(r"MinMultiplier\s*=\s*([\d.]+)", inner)
            mx = re.search(r"MaxMultiplier\s*=\s*([\d.]+)", inner)
            if mn:
                tiers[tier] = (float(mn.group(1)), float(mx.group(1)) if mx else float(mn.group(1)))
    if tiers:
        results.append({"trait": trait, "tiers": tiers, "inherit": INHERIT.get(trait)})


def fill(t):
    """按 InheritFrom 补全缺失档位。"""
    seen = set()
    cur = t["trait"]
    tiers = dict(t["tiers"])
    while len(tiers) < 4 and cur in INHERIT and cur not in seen:
        seen.add(cur)
        cur = INHERIT[cur]
        for r in results:
            if r["trait"] == cur:
                for k, v in r["tiers"].items():
                    tiers.setdefault(k, v)
                break
        else:
            break
    return tiers


filled = [(r["trait"], fill(r)) for r in results]
full = [(n, t) for n, t in filled if len(t) >= 4]

print("=== 完整 4 档的祝福: %d / %d ===" % (len(full), len(filled)))

sig = defaultdict(list)
for name, t in full:
    s = tuple((k, t[k]) for k in ("Common", "Rare", "Epic", "Heroic"))
    sig[s].append(name)

print("\n=== 倍率组合（完整 4 档，按出现次数）===")
for s, names in sorted(sig.items(), key=lambda x: -len(x[1])):
    print("\n【%d 个】" % len(names))
    for k, (mn, mx) in s:
        rng = ("%.2f" % mn) if mn == mx else ("%.2f~%.2f" % (mn, mx))
        print("   %-8s x%s" % (k, rng))
    print("   " + ", ".join(names[:6]))

# 主流组合统计
print("\n\n=== 主流档位的实际倍率范围 ===")
for tier in ("Rare", "Epic", "Heroic"):
    vals = [t[tier][0] for _, t in full if tier in t]
    if not vals:
        continue
    cnt = Counter(vals)
    print("\n%s 档（共 %d 个祝福）:" % (tier, len(vals)))
    for v, n in sorted(cnt.items()):
        print("   x%.2f  → %d 个祝福" % (v, n))
