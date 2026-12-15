import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HADES_KB_TOKEN", "vmdev")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
mine.TOKEN = "vmdev"

r = mine.mine("杖1特攻打特效还是物理", game="hades2", want_save=False)
print("=== 挖过哪里 ===")
for s in r["searched"]:
    print(" ", s)
print("=== 证据 ===")
for e in r["evidence"][:8]:
    print("  [%s] %s" % (e["id"], e["src"]))

print()
print("=== hades2 Scripts 里的武器相关文件 ===")
import os
d = r"D:\hades-kb\raw\hades2\Scripts"
for fn in sorted(os.listdir(d)):
    if "weapon" in fn.lower() or "torch" in fn.lower():
        print("  ", fn, os.path.getsize(os.path.join(d, fn)) // 1024, "KB")
