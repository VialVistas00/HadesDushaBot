# -*- coding: utf-8 -*-
import sys, io, os, json, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

V = {
    "19:59:42": ("本轮补条目",
                 "h1_cerberus_treat：确认定义在 ConditionalItemData.lua:4013"
                 "（ActivateNames = HouseCerberusTreats01）；「出现规律」确认数据层没有，"
                 "条目里写明扫过 LootData/RoomData/EncounterData/Interactables 与 zh-CN 文本均无"),
}
hits = S.scan_sent_messages()
doc = {"handled": []}
if os.path.exists(S.HANDLED_PATH):
    doc = json.loads(open(S.HANDLED_PATH, encoding="utf-8").read())
doc.setdefault("handled", [])
existing = {it.get("key") for it in doc["handled"]}
now = datetime.datetime.now().isoformat(timespec="seconds")
added = 0
for h in hits:
    key = S.make_key("answer_giveup", json.dumps(h, ensure_ascii=False))
    if key in existing:
        continue
    t = h.get("time") or ""
    verdict, note = V.get(t, ("未分类", ""))
    doc["handled"].append({"key": key, "at": now, "round": "2026-11-27T04:00 巡检轮次",
                           "summary": "[%s] %s" % (verdict, note),
                           "evidence": "words=%s" % "、".join(h.get("words") or [])})
    existing.add(key); added += 1
    print("  [记账] %s  %s" % (t, verdict))
with open(S.HANDLED_PATH, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print("[OK] 新增 %d，台账共 %d" % (added, len(doc["handled"])))
