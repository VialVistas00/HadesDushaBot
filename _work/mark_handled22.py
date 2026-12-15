# -*- coding: utf-8 -*-
"""把本轮 13 条回答推脱逐条记账，并写明处置结论。
key 用 scan_gaps 自己的 make_key 生成，保证与扫描端一致。
"""
import sys, io, os, json, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

# 时间戳 -> 处置结论
VERDICT = {
    "06:14:19": ("已能答", "库里已有 SpearTeleportTrait 完整解锁链（aspects_full），"
                          "当时 bot 未查到；本轮实测 lookup('矛2怎么解锁') 正常命中"),
    "06:15:13": ("本轮补条目", "新增 aspects_ui_unlock：六把武器全解锁 + 生涯拿到过 1 个泰坦之血"
                             "（GameStateFlagData.lua:13-17），纠正了「泰坦之血够就能献」的旧说法"),
    "06:41:36": ("已能答", "库里 romance_gift_mechanic 已覆盖送礼机制与好感上限"),
    "09:03:16": ("合理推脱", "版本改动历史不在游戏资源里；库只收游戏内文本与机制，"
                           "扫过 CodexData/NPCData 无「追逐战删除」相关文本"),
    "09:07:18": ("已能答", "19:46 已补 yarn_final.json（val_yarn_final，1402 字）；本条是补齐前的旧回复"),
    "10:33:40": ("合理推脱", "「马头」在 NPCData/CodexData/zh-CN Text 全库 grep 均无命中，"
                           "需用户指明是哪款游戏或别称"),
    "11:34:04": ("已能答", "同上，val_yarn_final 已覆盖"),
    "11:41:40": ("已能答", "val_yarn_final 已含 AddSuperRarityBoost 与稀有度阶梯说明"),
    "11:52:38": ("已能答", "val_rarity_multiplier 已含三组倍率梯队（1502 字）"),
    "11:55:47": ("已能答", "val_yarn_final + val_rarity_multiplier 联合可答"),
    "12:07:40": ("本轮补条目", "新增 val_aphrodite_secondary：AphroditeSecondaryTrait BaseValue=1.8 "
                             "× ShopTier1Trait RarityLevels（TraitData.lua:8115/14-32）；"
                             "并给 val_rarity_multiplier 补「爱神特攻」等 4 个别名"),
    "13:37:49": ("本轮补条目", "新增 enemy_shadebow_unit：给出完整血量/攻击距离/蓄力1.35s/前摇0.5s/"
                             "躲掩体1.7s 等参数；「一次射几箭」确认不在脚本资源里，"
                             "已写明扫过 WeaponData.lua/EnemyData.lua、无 ProjectileData.lua、ShadeArrow 0 处"),
    "13:51:00": ("合理推脱", "墨利诺厄/扎格列欧斯的年龄无官方数字，库与源码都没有；"
                           "能确认的出生时点（CodexData_Hades_01）已在答案里"),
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
        "round": "2026-11-26T22:00 巡检轮次",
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
