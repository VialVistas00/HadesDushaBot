import os
import re
import json
import base64
from collections import Counter

KB = r"D:\hades-kb"
LIB = os.path.join(KB, "index", "recipe_lib.json")
lib = json.loads(open(LIB, encoding="utf-8").read())

lines = []

RAW_FIELDS = re.compile(
    r'(Required[A-Za-z]*|MaxedRequirement|CompleteGameStateRequirements|'
    r'UnlockGameStateRequirements|GameStateRequirements|NamedRequirements[A-Za-z]*)'
)

hits = Counter()
examples = {}
for g in lib:
    for rid, r in lib[g].items():
        flat = r.get("flat")
        if not isinstance(flat, list):
            continue
        for line in flat:
            if not isinstance(line, str):
                continue
            m = RAW_FIELDS.search(line)
            if m:
                hits[m.group(1)] += 1
                if m.group(1) not in examples:
                    examples[m.group(1)] = (g, rid, r.get("title"), line.strip()[:140])

lines.append("=== flat 里残留的原始字段名 ===")
for k, n in hits.most_common(25):
    lines.append(f"  {k}: {n} 次")
    if k in examples:
        g, rid, t, ex = examples[k]
        lines.append(f"      例: {g}/{rid} 「{t}」")
        lines.append(f"          {ex}")

lines.append("")
lines.append("=== title 是裸 ID 的条目 ===")
bare = []
for g in lib:
    for rid, r in lib[g].items():
        t = r.get("title") or ""
        if re.fullmatch(r"[A-Za-z0-9_]+", t):
            bare.append((g, rid, t, r.get("kind")))
lines.append(f"  合计 {len(bare)} 条")
for g, rid, t, k in bare[:25]:
    lines.append(f"    {g} | {k} | {t}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
