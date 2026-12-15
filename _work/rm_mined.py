# -*- coding: utf-8 -*-
"""从 recipe_lib.json 删除 mined_* 条目（merge_faq 只清 MANAGED_KINDS，清不掉"深挖结论"）。"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
LIB = r"D:\hades-kb\index\recipe_lib.json"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

lib = json.loads(open(LIB, encoding="utf-8").read())
removed = []
for g in list(lib.keys()):
    d = lib[g]
    if not isinstance(d, dict):
        continue
    for rid in [k for k in d if str(k).startswith("mined_")]:
        t = (d[rid].get("title") or "")[:40]
        del d[rid]
        removed.append((g, rid, t))

print("删除 %d 条：" % len(removed))
for g, rid, t in removed:
    print("  [%s] %-24s %s" % (g, rid, t))

if not removed:
    print("[=] 没有 mined_* 条目")
    sys.exit(0)

bak = LIB + ".bak-rmmined-" + TS
shutil.copy2(LIB, bak)
print("备份:", os.path.basename(bak))
json.dump(lib, open(LIB, "w", encoding="utf-8"), ensure_ascii=False)
print("[OK] 写回 | hades1=%d hades2=%d" % (len(lib.get("hades1", {})), len(lib.get("hades2", {}))))
