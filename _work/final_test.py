import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import importlib
import recipe_lookup as rl
importlib.reload(rl)

TESTS = [
    "盾4", "矛4", "剑4", "弓4", "拳4", "炮4",
    "盾四", "混沌之盾第四形态",
    "贝奥武夫形态怎么解锁",
    "hades存档文件在哪里",
    "hades2 怎么才能见到老爹",
    "存档迁移到steam",
    "xbox版哈迪斯存档在哪",
    "虚空宝扇是什么",
    "灰飞烟灭是什么效果",
    "黑魂是什么",
]

lines = []
passed = 0
for q in TESTS:
    try:
        r = rl.lookup(q)
        if r:
            passed += 1
            out = rl.format_recipe(r)
            first = (out or "").split("\n")[0][:60]
            lines.append(f"[OK  ] {q:22s} -> {first}")
        else:
            lines.append(f"[MISS] {q:22s}")
    except Exception as e:
        lines.append(f"[ERR ] {q:22s} -> {type(e).__name__}: {e}")

lines.append("")
lines.append(f"通过 {passed}/{len(TESTS)}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
