import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
QS = [("伴偶菲迪持续多久", "hades1"), ("关羽形态提升多少", "hades1"),
      ("自动收回的加成是多少", "hades1"), ("炫目之光的加成是多少", "hades1"),
      ("罗摩形态效果有多强", "hades1"), ("长明蓄力时间", "hades2")]
for q, g in QS:
    r = mine.mine(q, game=g, want_save=False)
    print("=" * 60)
    print(q, "| ok:", r["ok"])
    for c in r["conclusion"][:2]:
        print("   ", c[:150])
