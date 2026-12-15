# -*- coding: utf-8 -*-
"""词表扩容后 key 变化，6 条历史项重报 + 1 条新的（18:48）。
按时间戳映射既有结论重新记账。"""
import sys, io, os, json, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

V = {
    "11:41:40": ("已能答", "val_yarn_final + val_rarity_multiplier 已覆盖；此为补齐前旧回复"),
    "11:55:47": ("已能答", "同上"),
    "12:07:40": ("已能答", "val_aphrodite_secondary（01:00 轮新建）已给出 1.8 × 档位倍率"),
    "13:37:49": ("已能答", "enemy_shadebow_unit（22:00 轮新建）已给出全部行为参数"),
    "14:50:47": ("已能答", "h2_staff_special（23:00 轮新建）已给出 Damage=40/80 与「没有物理魔法分类」"),
    "16:50:31": ("已能答", "同上；该轮根因是工具路由，已修 tool_entry + preset"),
    "18:48:20": ("本轮补条目", "h2_staff_attack：杖1普攻四段 20/25/60/160×2，"
                              "数据在 PlayerWeapons.sjson:742/824/911/998 → "
                              "PlayerProjectiles.sjson:1048/1112/1168/1269。"
                              "另：本条的「取不那段数字」暴露 GIVEUP 词表缺「取不」，已补"),
}

hits = S.scan_sent_messages()
print("扫到 %d 条" % len(hits))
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
    doc["handled"].append({"key": key, "at": now, "round": "2026-11-27T03:00 巡检轮次",
                           "summary": "[%s] %s" % (verdict, note),
                           "evidence": "words=%s" % "、".join(h.get("words") or [])})
    existing.add(key); added += 1
    print("  [记账] %s  %s" % (t, verdict))
with open(S.HANDLED_PATH, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print()
print("[OK] 新增 %d 条，台账共 %d 条" % (added, len(doc["handled"])))
