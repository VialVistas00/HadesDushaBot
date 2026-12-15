import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HADES_KB_TOKEN", "vmdev")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
mine.TOKEN = "vmdev"

q = "杖1特攻打特效还是物理"
print("候选:", mine.candidates(q, "hades2"))
print()
# 看检索给了什么
d = mine._api("/search", {"q": q, "limit": 8, "game": "hades2"})
if d and d.get("ok"):
    for t in (d.get("text") or [])[:8]:
        print("  [%s] %s :: %s" % (t["game"], t["id"], (t.get("text") or "")[:60]))
else:
    print("  检索失败", d)
print()
# 源码里到底有什么跟火炬特攻相关
for ident in ("WeaponTorch", "WeaponData_Torch", "TorchSpecial", "WeaponStaffBolt"):
    for g in ("hades2",):
        hits = mine.find_ident(ident, g)
        print(f"  {g} {ident}: {len(hits)} 个块" + (f" ({hits[0][0]}:{hits[0][1]})" if hits else ""))
