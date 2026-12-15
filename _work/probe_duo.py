# -*- coding: utf-8 -*-
import sys, io, os, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import recipe_lookup as R

print("=" * 78)
print("一、库里含「双重祝福 / Duo / 双审批」的条目")
print("=" * 78)
for game in ("hades1", "hades2"):
    lib = R.load().get(game, {})
    hits = []
    for k, v in lib.items():
        blob = (v.get("title") or "") + (v.get("answer") or "") + " ".join(v.get("aliases") or [])
        if re.search(r"双重祝福|双神祝福|DuoBoon|DuoBoon|双审批|DualBoon", blob):
            hits.append((k, (v.get("title") or "")[:50]))
    print("  %s: %d 条" % (game, len(hits)))
    for k, t in hits[:10]:
        print("    - %-32s %s" % (k, t))

print()
print("=" * 78)
print("二、直接问法实测")
print("=" * 78)
for q in ["双重祝福", "双审批", "双神祝福", "Duo祝福", "杖1特攻", "杖特攻",
          "女巫之杖", "杖1特攻打特效还是物理"]:
    r = R.lookup(q, game=None)
    rid = (r or {}).get("id")
    g = (r or {}).get("game")
    print("  %-22s -> %-34s (%s)" % (q, str(rid), g))

print()
print("=" * 78)
print("三、hades2 里含 Staff / 杖 的条目")
print("=" * 78)
lib2 = R.load().get("hades2", {})
for k, v in lib2.items():
    blob = (v.get("title") or "") + " ".join(v.get("aliases") or [])
    if re.search(r"杖|Staff", blob):
        print("  - %-36s %s" % (k, (v.get("title") or "")[:52]))
