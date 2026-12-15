# -*- coding: utf-8 -*-
import sys, io, os, json, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

VERDICT = {
    "14:50:47": ("本轮补条目",
                 "新增 h2_staff_special：杖特攻真实数值 Damage=40（ProjectileStaffBall，"
                 "PlayerProjectiles.sjson:1616）/ 蓄力 80 + 半径 330（:1702）；"
                 "并查实 hades2 的 DamageType 只有 Ally/Enemy/Neutral（阵营），"
                 "武器文件里的 Physical/Magical 全是音效名 —— bot 当时「伤害类型字段是 DamageType」"
                 "这个方向本身就是错的"),
    "14:51:19": ("本轮补条目",
                 "用户随后自己澄清是「双重祝福」（22:53:01）。新增 h2_duo_boon："
                 "IsDuoBoon=true，判定走 SeleneDuosUnlocked + MetGods.<神>Upgrade 或 "
                 "Force<神>BoonKeepsake（TraitData_Talent.lua:529-553）；"
                 "并把「双审批」「双神户」作为错别字别名收进去"),
}

hits = S.scan_sent_messages()
print("扫到推脱 %d 条" % len(hits))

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
    verdict, note = VERDICT.get(t, ("未分类", ""))
    doc["handled"].append({
        "key": key,
        "at": now,
        "round": "2026-11-26T23:00 巡检轮次",
        "summary": "[%s] %s" % (verdict, note),
        "evidence": "words=%s" % "、".join(h.get("words") or []),
    })
    existing.add(key)
    added += 1
    print("  [记账] %s  %s" % (t, verdict))

with open(S.HANDLED_PATH, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print()
print("[OK] 新增记账 %d 条，台账共 %d 条" % (added, len(doc["handled"])))
