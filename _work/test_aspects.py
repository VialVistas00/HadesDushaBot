import sys
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

TESTS = [
    "盾2", "盾3", "盾二", "盾三", "盾2是什么", "盾3是什么",
    "卡俄斯形态", "宙斯形态", "盾1", "盾4",
    "剑2", "矛3", "弓2", "拳3", "炮2",
    "形态编号", "扎格列欧斯形态", "亚瑟形态",
]

for q in TESTS:
    r = rl.lookup(q)
    if r:
        first = (rl.format_recipe(r) or "").split("\n")[0][:60]
        print("[OK] %-14s -> %s" % (q, first))
    else:
        print("[MISS] %s" % q)
