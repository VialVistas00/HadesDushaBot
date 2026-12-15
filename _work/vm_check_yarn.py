import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
from recipe_lookup import lookup, format_recipe
for q in ["纱线", "阿里阿德涅的纱线提升多少", "纱线提升多少稀有度"]:
    r = lookup(q, game="hades1")
    print("=" * 60)
    print("问:", q, "->", "命中" if r else "未命中")
    if r:
        out = format_recipe(r)
        print(out[:700])
