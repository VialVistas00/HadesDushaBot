import os, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HADES_KB_TOKEN", "vmdev")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
mine.TOKEN = "vmdev"
r = mine.mine("杖1特攻打特效还是物理", game="hades2", want_save=True)
print("结论数:", len(r["conclusion"]), "| ok:", r["ok"], "| 耗时ms:", r["elapsed_ms"])
for c in r["conclusion"][:3]:
    print("  ·", c[:150])
print("recorded:", r["recorded"])
p = r"D:\hades-kb\data\mined.json"
if os.path.exists(p):
    d = json.load(open(p, encoding="utf-8"))
    print("mined.json entries:", len(d.get("entries", [])))
