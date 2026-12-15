import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

TESTS = [
    # 地表路线
    "地表路线怎么解锁", "怎么去地表", "奥林匹斯山怎么去", "地表门打不开",
    "畅通无阻", "地表门又锁了", "塞勒涅不见了",
    "停息风暴", "冥界还是地表",
    # 系统解锁
    "祭坛怎么解锁", "炼金锅怎么解锁", "混沌怎么解锁", "换装店怎么解锁",
    "信箱怎么解锁", "真结局怎么开", "赫卡忒不见了", "快到真结局",
    # 之前覆盖的
    "盾4", "关羽形态怎么解锁", "墨盖拉好感", "hades存档文件在哪里",
    "虚空宝扇", "灰飞烟灭", "黑魂",
]

lines = []
miss = []
for q in TESTS:
    try:
        r = rl.lookup(q)
        if r:
            out = (rl.format_recipe(r) or "").split("\n")[0][:52]
            lines.append(f"[OK] {q:22s} -> {out}")
        else:
            miss.append(q)
            lines.append(f"[MISS] {q}")
    except Exception as e:
        miss.append(q)
        lines.append(f"[ERR] {q} -> {e}")

lines.append("")
lines.append(f"通过 {len(TESTS)-len(miss)}/{len(TESTS)}")
if miss:
    lines.append("未命中: " + ", ".join(miss))

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
