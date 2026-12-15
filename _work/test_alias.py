import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import recipe_lookup as rl

TESTS = [
    "盾4",
    "盾四",
    "盾的第四形态",
    "贝奥武夫形态怎么解锁",
    "贝奥武夫",
    "矛4",
    "关羽形态",
    "剑4",
    "亚瑟",
    "弓4",
    "罗摩",
    "拳4",
    "吉尔伽美什",
    "炮4",
    "路西法",
    "混沌之盾第四形态",
    "埃癸斯 第四形态",
]

lines = []
for q in TESTS:
    try:
        r = rl.lookup(q)
        if r:
            lines.append(f"[OK  ] {q:20s} -> {r.get('id'):28s} {r.get('title')}  ({r.get('weapon')})")
        else:
            lines.append(f"[MISS] {q:20s} -> None")
    except Exception as e:
        lines.append(f"[ERR ] {q:20s} -> {type(e).__name__}: {e}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
