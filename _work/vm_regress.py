import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
for q in ("Boss房间为什么不能召唤伴偶", "双重祝福在双神房为什么不能出现", "阿里阿德涅的纱线提升多少"):
    r = mine.mine(q, want_save=False)
    print("=" * 56)
    print(q, "| ok:", r["ok"], "| ms:", r["elapsed_ms"])
    for c in r["conclusion"][:2]:
        print("  ", c[:160])
