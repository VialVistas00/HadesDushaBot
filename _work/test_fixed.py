import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

# 挑之前 flat 里有原始字段名的条目
TESTS = [
    "承包商的豪华办公桌",
    "命运小预言清单",
    "华美的莱雅琴",
    "亚瑟形态怎么解锁",
    "冥府钥匙",
    "泰坦之血",
    "暗夜纺锤",
]

lines = []
for q in TESTS:
    r = rl.lookup(q)
    lines.append("=" * 55)
    lines.append(f"查询: {q}")
    if not r:
        lines.append("  [MISS]")
        continue
    out = rl.format_recipe(r) or ""
    lines.append(out[:1100])
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
