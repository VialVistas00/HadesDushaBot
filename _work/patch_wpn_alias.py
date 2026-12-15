# -*- coding: utf-8 -*-
"""给 aspect_map_all 补「武器全名 / 形态一览」别名。
原本单问「混沌之盾」「永恒之矛」会返回 None（weapon=N分不对、num 为空），
用户体验是「没有找到」，而总表里其实有完整对照。

安全性：更细的问法（"混沌之盾第3形态" 8 字）比新增的 "混沌之盾"（5 字）更长，
lookup 别名按长度优先，不会被抢走。
"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\data\aspect_map.json"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

ADD = ["冥界之刃", "永恒之矛", "混沌之盾", "索心弓", "双子之拳", "狮鹫坚炮",
       "武器形态有哪些", "形态一览", "各武器形态", "所有武器形态"]

doc = json.loads(open(P, encoding="utf-8").read())
done = False
for e in doc["entries"]:
    if e["id"] != "aspect_map_all":
        continue
    al = list(e.get("aliases") or [])
    before = len(al)
    for a in ADD:
        if a not in al:
            al.append(a)
    e["aliases"] = al
    print("aspect_map_all aliases: %d -> %d" % (before, len(al)))
    print("新增:", [a for a in ADD if a in al])
    done = True

if not done:
    print("[!] 未找到 aspect_map_all")
    sys.exit(1)

bak = P + ".bak-wpnalias-" + TS
shutil.copy2(P, bak)
print("备份:", os.path.basename(bak))
with open(P, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print("[OK] 写回")
