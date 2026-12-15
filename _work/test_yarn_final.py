import sys
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

QS = ["纱线", "阿里阿德涅的纱线", "纱线加多少", "提一档", "两种纱线", "强化纱线"]

for q in QS:
    r = rl.lookup(q)
    if r:
        print("[OK] %-16s -> %s" % (q, (rl.format_recipe(r) or "").split("\n")[0][:55]))
    else:
        print("[MISS] %s" % q)

print()
print("=" * 55)
print("完整输出：纱线")
print("=" * 55)
r = rl.lookup("纱线")
print((rl.format_recipe(r) or "")[:1800])
