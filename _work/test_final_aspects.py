import sys
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

QS = [
    "盾2", "盾3", "剑2", "剑3", "矛2", "矛3", "弓2", "弓3", "拳2", "拳3", "炮2", "炮3",
    "亚瑟形态怎么解锁", "路西法怎么开", "罗摩形态",
    "形态编号", "剑4", "拳4",
]

miss = []
for q in QS:
    r = rl.lookup(q)
    if r:
        t = (rl.format_recipe(r) or "").split("\n")[0][:52]
        print("[OK] %-16s %s" % (q, t))
    else:
        miss.append(q)
        print("[MISS] %s" % q)

print()
print("通过 %d/%d" % (len(QS) - len(miss), len(QS)))

print()
print("=" * 55)
print("样例：剑2（普通形态，直接买）")
print("=" * 55)
r = rl.lookup("剑2")
print((rl.format_recipe(r) or "")[:800])

print()
print("=" * 55)
print("样例：剑4（隐藏形态，带原话）")
print("=" * 55)
r = rl.lookup("剑4")
print((rl.format_recipe(r) or "")[:1400])
