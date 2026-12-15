import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

TESTS = [
    # 新增：难度系统
    "敌手之誓", "敌手之誓怎么开", "Boss难度怎么调", "怎么让boss变强",
    "海与渊之敌手", "山与原之敌手", "朽与亡之敌手",
    # 新增：锤子与天赋
    "锤子怎么不出", "Daedalus Hammer", "天赋怎么解锁", "法术怎么解锁",
    # 上一轮
    "地表路线怎么解锁", "地表门又锁了", "停息风暴", "祭坛怎么解锁",
    "炼金锅怎么解锁", "混沌怎么解锁", "真结局怎么开", "赫卡忒不见了",
    # 更早
    "盾4", "关羽形态怎么解锁", "墨盖拉好感", "hades存档文件在哪里", "虚空宝扇",
]

lines = []
miss = []
for q in TESTS:
    try:
        r = rl.lookup(q)
        if r:
            out = (rl.format_recipe(r) or "").split("\n")[0][:48]
            lines.append(f"[OK] {q:20s} -> {out}")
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
