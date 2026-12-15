import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HADES_KB_TOKEN", "vmdev")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
mine.TOKEN = "vmdev"
for q, g in [("杖1特攻打特效还是物理", "hades2"),
             ("火炬特技吃不吃攻速", "hades2"),
             ("阿里阿德涅的纱线提升多少", "hades1")]:
    r = mine.mine(q, game=g, want_save=False)
    print("=" * 66)
    print(q, "| ok:", r["ok"], "| ms:", r["elapsed_ms"])
    for c in r["conclusion"][:3]:
        print("   ·", c[:150])
