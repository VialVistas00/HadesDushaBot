import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
for q in ("关羽形态怎么解锁", "路西法形态怎么获得", "赫菲斯托斯怎么解锁"):
    r = mine.mine(q, game="hades1", want_save=False)
    print("=" * 60)
    print(q, "| ok:", r["ok"])
    for c in r["conclusion"][:2]:
        print("  ", c[:220])
