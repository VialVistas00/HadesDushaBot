# -*- coding: utf-8 -*-
"""修回归 + 根治别名不足：
1) 撤销 aspect_map_all 的裸武器名别名（它会抢「冥界之刃第一形态」这类问法）
2) 给 24 条形态补中文数字别名（原条目只有「第1形态」没有「第一形态」）
"""
import sys, io, os, re, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

BARE = {"冥界之刃", "永恒之矛", "混沌之盾", "索心弓", "双子之拳", "狮鹫坚炮"}
CN = {1: "一", 2: "二", 3: "三", 4: "四"}
TITLE = re.compile(r'^\s*([剑矛盾弓拳炮])\s*([1-4])\s*=\s*(.+?)第[一二三四]形态')

# ---------- 1) aspect_map.json ----------
P1 = os.path.join(KB, "data", "aspect_map.json")
d1 = json.loads(open(P1, encoding="utf-8").read())
for e in d1["entries"]:
    if e["id"] == "aspect_map_all":
        before = len(e.get("aliases") or [])
        e["aliases"] = [a for a in (e.get("aliases") or []) if a not in BARE]
        print("aspect_map_all aliases: %d -> %d（撤掉裸武器名 %d 个）"
              % (before, len(e["aliases"]), before - len(e["aliases"])))
        print("  保留:", e["aliases"])
bak1 = P1 + ".bak-wpnrevert-" + TS
shutil.copy2(P1, bak1)
json.dump(d1, open(P1, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] 写回", os.path.basename(P1), "| 备份", os.path.basename(bak1))

# ---------- 2) aspects_full.json 24 条补中文数字别名 ----------
P2 = os.path.join(KB, "data", "aspects_full.json")
d2 = json.loads(open(P2, encoding="utf-8").read())
n = 0
for e in d2["entries"]:
    m = TITLE.match(e.get("title") or "")
    if not m:
        continue
    short, numc, full = m.group(1), int(m.group(2)), m.group(3).strip()
    cn = CN[numc]
    new = [
        "%s第%s形态" % (full, cn),
        "%s第%s个形态" % (full, cn),
        "%s第%s形态" % (short, cn),
        "%s第%d个形态" % (short, numc),
        "%s%s形态" % (short, cn),
        "%s%s形态" % (full, cn),
        "%s的第%s形态" % (full, cn),
    ]
    al = list(e.get("aliases") or [])
    before = len(al)
    for a in new:
        if a and a not in al:
            al.append(a)
    e["aliases"] = al
    n += 1
    print("  %-6s aliases %d -> %d" % ("%s%d" % (short, numc), before, len(al)))
bak2 = P2 + ".bak-cnalias-" + TS
shutil.copy2(P2, bak2)
json.dump(d2, open(P2, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] 补别名 %d 条 | 备份 %s" % (n, os.path.basename(bak2)))
