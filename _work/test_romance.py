import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

TESTS = [
    "墨盖拉好感怎么满",
    "和墨盖拉在一起",
    "塔纳托斯好感",
    "Thanatos 怎么攻略",
    "能不能同时攻略墨盖拉和塔纳托斯",
    "蜜酒最多送几次",
    "Be with Megaera",
]

lines = []
for q in TESTS:
    r = rl.lookup(q)
    lines.append("=" * 60)
    if r:
        lines.append(f"查询: {q}")
        out = rl.format_recipe(r) or ""
        lines.append(out[:1400])
    else:
        lines.append(f"查询: {q}")
        lines.append("[MISS] 未命中")
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
