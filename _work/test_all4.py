import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

TESTS = [
    # 本轮新增
    "奥林匹斯神什么时候出现", "神怎么不来", "为什么没有神给祝福",
    "野外NPC冷却", "阿尔忒弥斯不出", "涅墨西斯什么时候来",
    "堆叠升级", "祝福能叠加吗",
    "奥德修斯不见了", "奥德修斯为什么消失",
    "好感事件冷却", "摩罗斯好感", "为什么好感事件不出",
    "调查点", "混沌门冷却",
    # 回归
    "敌手之誓", "锤子怎么不出", "天赋怎么解锁", "法术怎么解锁",
    "地表路线怎么解锁", "祭坛怎么解锁", "盾4", "墨盖拉好感",
]

lines = []
miss = []
for q in TESTS:
    try:
        r = rl.lookup(q)
        if r:
            out = (rl.format_recipe(r) or "").split("\n")[0][:46]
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
