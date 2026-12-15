# -*- coding: utf-8 -*-
"""记账：3 条推脱 + 1 条质疑。"""
import sys, io, os, json, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

V_GIVEUP = {
    "16:50:31": ("已修+补条目",
                 "h2_staff_special（23:00 建的）一直没被用上，根因是 hades_recipe 描述自称"
                 "「怎么解锁专用」+ tool_entry 只查原文。本轮改了两处：hades_recipe 改为「首选工具」"
                 "并列出数值/编号类用途；tool_entry 先查 recipe_lib 同 id 条目。"
                 "实测 tool_entry(ShieldRushBonusProjectileTrait) 现在直接返回「盾2 = 卡俄斯形态」"),
    "16:56:21": ("合理推脱",
                 "「50 热武器 bd」是玩家配装统计，游戏数据里本来就没有。"
                 "库里能提供的是各武器形态的数值与机制，配装属于玩家经验，不编"),
    "17:01:28": ("本轮补条目",
                 "h2_torch_special：WeaponData_Torch.lua:187-192 明确写了 "
                 "SpeedPropertyChanges → ChargeTime，即特技蓄力（0.925s）吃攻速；"
                 ":165-168 普攻走的是 Cooldown。字段一直都在，bot 说「没拿到」是没查到位"),
}
V_CHALLENGE = {
    "00:58:38": ("误答已确认·本轮修根因",
                 "用户质疑成立：bot 16:56:21 说「盾3冲撞接强化投盾」，正确是盾2（卡俄斯）。"
                 "16:58:55 又推说「编号谁叫盾2盾3，库里没写死」——实际库里 aspect_map_all / "
                 "aspect_shield2/3 / 24 条形态都写死了编号。根因是 bot 全程用 hades_source/hades_entry，"
                 "0 次 hades_recipe，而 tool_entry 只返回游戏文本原文看不到编号。"
                 "本轮已修 hades_recipe 描述 + tool_entry 先查 recipe_lib，实测 tool_entry 返回「盾2/盾3」"),
}

now = datetime.datetime.now().isoformat(timespec="seconds")
doc = {"handled": []}
if os.path.exists(S.HANDLED_PATH):
    doc = json.loads(open(S.HANDLED_PATH, encoding="utf-8").read())
doc.setdefault("handled", [])
existing = {it.get("key") for it in doc["handled"]}

added = 0
# 推脱
for h in S.scan_sent_messages():
    key = S.make_key("answer_giveup", json.dumps(h, ensure_ascii=False))
    if key in existing:
        continue
    t = h.get("time") or ""
    verdict, note = V_GIVEUP.get(t, ("未分类", ""))
    doc["handled"].append({"key": key, "at": now, "round": "2026-11-27T01:00 巡检轮次",
                           "summary": "[%s] %s" % (verdict, note),
                           "evidence": "words=%s" % "、".join(h.get("words") or [])})
    existing.add(key); added += 1
    print("  [推脱 记账] %s  %s" % (t, verdict))

# 质疑
import re
p = os.path.join(r"C:\qq-bridge", "state", "qq-activity.log")
for l in open(p, encoding="utf-8", errors="ignore").read().split("\n"):
    if "消息已入未读" not in l:
        continue
    if "写反了" not in l:
        continue
    key = S.make_key("user_challenge", l.strip()[:300])
    if key in existing:
        continue
    m = re.search(r"\[(\d\d:\d\d:\d\d)\]", l)
    t = m.group(1) if m else ""
    verdict, note = V_CHALLENGE.get(t, ("未分类", ""))
    doc["handled"].append({"key": key, "at": now, "round": "2026-11-27T01:00 巡检轮次",
                           "summary": "[%s] %s" % (verdict, note),
                           "evidence": l.strip()[:200]})
    existing.add(key); added += 1
    print("  [质疑 记账] %s  %s" % (t, verdict))

with open(S.HANDLED_PATH, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print()
print("[OK] 新增 %d 条，台账共 %d 条" % (added, len(doc["handled"])))
