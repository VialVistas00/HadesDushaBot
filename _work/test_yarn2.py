import sys
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

TESTS = [
    "阿里阿德涅的纱线",
    "纱线",
    "稀有度加成",
    "纱线具体数值",
    "仙酒稀有度",
]

for q in TESTS:
    r = rl.lookup(q)
    print("=" * 52)
    print("Q:", q)
    if r:
        out = rl.format_recipe(r) or ""
        print(out[:600])
    else:
        print("  [MISS]")
    print()
