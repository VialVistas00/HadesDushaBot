import os
import re
import json
import base64

KB = r"D:\hades-kb"
LIB = os.path.join(KB, "index", "recipe_lib.json")

lines = []

# 1) 统计库里各类 kind 的“有无 answer”情况
lib = json.loads(open(LIB, encoding="utf-8").read())
from collections import Counter, defaultdict

stat = defaultdict(lambda: [0, 0])
for g in lib:
    for rid, r in lib[g].items():
        k = r.get("kind", "?")
        stat[k][0] += 1
        if r.get("answer"):
            stat[k][1] += 1

lines.append("=== 各 kind 的条目数 / 有人工答案数 ===")
for k, (tot, ans) in sorted(stat.items(), key=lambda x: -x[1][0]):
    lines.append(f"  {k}: {tot} 条，其中有 answer 的 {ans} 条")

# 2) 找 conditions 为空的（这些是“查得到但答不完整”的高风险条目）
lines.append("")
lines.append("=== conditions 为空的条目（noAction 高风险）===")
empty = []
for g in lib:
    for rid, r in lib[g].items():
        if r.get("kind") in ("社区常识", "系统机制", "好感事件", "路线解锁"):
            continue
        conds = r.get("conditions") or []
        if not conds:
            empty.append((g, rid, r.get("kind"), r.get("title")))
lines.append(f"  合计 {len(empty)} 条")
for g, rid, k, t in empty[:15]:
    lines.append(f"    {g} | {k} | {rid} | {t}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
