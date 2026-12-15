import os
import json
import base64
import random

KB = r"D:\hades-kb"
LIB = os.path.join(KB, "index", "recipe_lib.json")
lib = json.loads(open(LIB, encoding="utf-8").read())

lines = []

# 抽样看 5 种典型“答不完整”的条目结构
samples = [
    ("hades1", "SwordConsecrationTrait"),   # 武器形态
    ("hades1", "GhostAdminDesk"),           # 商店道具
    ("hades2", "BaseStaffAspect2"),         # 裸 ID
    ("hades2", "CodexData_0079"),           # 图鉴
]
for g, rid in samples:
    r = lib.get(g, {}).get(rid)
    if not r:
        lines.append(f"=== {g}/{rid}: 不存在 ===")
        continue
    lines.append(f"=== {g}/{rid} ===")
    for k, v in r.items():
        if k in ("conditions", "flat"):
            s = str(v)
            lines.append(f"  {k}: {s[:200]}")
        elif k in ("aliases", "sources"):
            lines.append(f"  {k}: {str(v)[:150]}")
        else:
            lines.append(f"  {k}: {str(v)[:200]}")
    lines.append("")

# 看 flat 字段的形态分布
lines.append("=== flat 字段类型分布 ===")
from collections import Counter
c = Counter()
for g in lib:
    for rid, r in lib[g].items():
        f = r.get("flat")
        c[type(f).__name__ if not isinstance(f, bool) else ("True" if f else "False")] += 1
for k, n in c.most_common():
    lines.append(f"  {k}: {n}")

# 看有 flat 是 list 的样例
lines.append("")
lines.append("=== flat 为 list 的样例（这些是能直接读的）===")
cnt = 0
for g in lib:
    for rid, r in lib[g].items():
        f = r.get("flat")
        if isinstance(f, list) and f and cnt < 3:
            lines.append(f"  {g}/{rid} ({r.get('kind')}):")
            for x in f[:6]:
                lines.append(f"    - {str(x)[:130]}")
            cnt += 1

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
