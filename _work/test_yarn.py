import sys
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

TESTS = [
    "阿里阿德涅的纱线",
    "纱线稀有度加成",
    "TemporaryBoonRarityTrait",
]

for q in TESTS:
    r = rl.lookup(q)
    print("=" * 50)
    print("查询:", q)
    if r:
        print(rl.format_recipe(r))
    else:
        print("  [MISS]")
    print()
