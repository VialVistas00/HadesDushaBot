import sys
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

for q in ("纱线加多少", "阿里阿德涅的纱线", "稀有度有几档", "祝福出现概率"):
    r = rl.lookup(q)
    print("=" * 55)
    print("Q:", q)
    if r:
        print((rl.format_recipe(r) or "")[:900])
    else:
        print("  [MISS]")
    print()
