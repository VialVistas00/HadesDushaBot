# -*- coding: utf-8 -*-
"""A 类下钻：ShadeBowUnit（强弓手）到底一次射几箭。
必须追到实际调用点，不能看到 WeaponData 就当答案。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

def walk(root):
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if f.endswith((".lua", ".sjson", ".txt", ".json")):
                yield os.path.join(dp, f)

print("=" * 78)
print("一、全库 grep ShadeBowUnit（找定义与调用点）")
print("=" * 78)
hits = []
for fp in walk(SD1):
    try:
        txt = open(fp, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    if "ShadeBowUnit" not in txt:
        continue
    for m in re.finditer(r"ShadeBowUnit", txt):
        ln = txt[:m.start()].count("\n") + 1
        seg_start = txt.rfind("\n", 0, max(0, m.start() - 200))
        line = txt[seg_start + 1: txt.find("\n", m.start())]
        hits.append((os.path.relpath(fp, KB), ln, line.strip()[:170]))

print("命中 %d 处，按文件归类：" % len(hits))
from collections import Counter
c = Counter(h[0] for h in hits)
for f, n in c.most_common():
    print("  %-52s %d 处" % (f, n))

print()
print("=" * 78)
print("二、关键文件里的定义片段")
print("=" * 78)
TARGETS = ["EnemyData.lua", "EnemyData_Shade.lua", "WeaponData.lua", "ProjectileData.lua",
           "LootData.lua", "EncounterData.lua"]
for t in TARGETS:
    fp = os.path.join(SD1, t)
    if not os.path.isfile(fp):
        continue
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    ms = list(re.finditer(r"ShadeBowUnit", txt))
    if not ms:
        continue
    print("--- %s （%d 处）---" % (t, len(ms)))
    lines = txt.split("\n")
    for m in ms[:3]:
        ln = txt[:m.start()].count("\n")
        lo = max(0, ln - 3)
        hi = min(len(lines), ln + 45)
        print("  [line %d]" % (ln + 1))
        for i in range(lo, hi):
            s = lines[i]
            if s.strip():
                print("   %5d| %s" % (i + 1, s.rstrip()[:160]))
        print()
