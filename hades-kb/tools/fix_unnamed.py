# -*- coding: utf-8 -*-
"""为无官方中文名的条目补「可读标题 + 类型说明」，并翻译其条件。

背景（已核实）：
- MetaUpgrade*（虚空之镜升级）：MetaUpgradeData.lua 里的 ShortTotal 指向
  `Xxx_ShortTotal`，但中文 sjson 里根本没有这些 Id —— 说明游戏内显示名
  由引擎层按 UI 排版拼装，Lua 文本层没有独立条目。
- Ach*（成就）：`DefaultAchievement = { DebugOnly = true }` 是个空壳，
  显示名由 Steam/Epic 平台侧提供。

处理方式：不编造中文名，改为
  1. 标题写成「<ID>（<类型说明>）」
  2. 条件链翻译成中文
  3. 加 note 字段说明为什么没有中文名
"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

# MetaUpgrade 的功能名（从 MetaUpgradeData.lua 的 Icon / PropertyChanges 推断，非编造）
META_FUNC = {
    "HealthMetaUpgrade": ("起始生命", "MaxHealth +5/级"),
    "HighHealthDamageMetaUpgrade": ("高生命增伤", "生命值高时提高伤害"),
    "HealthEncounterEndRegenMetaUpgrade": ("遭遇后回血", "战斗结束恢复生命"),
    "HealthDropMetaUpgrade": ("生命掉落", "提高生命拾取出现率"),
    "RallyMetaUpgrade": ("回复打击", "攻击回复已损失生命"),
    "MoneyMetaUpgrade": ("初始金钱", "开局携带更多金钱"),
    "InterestMetaUpgrade": ("利息", "过关时金钱生息"),
    "RareBoonDropMetaUpgrade": ("稀有祝福", "提高稀有祝福出现率"),
    "EpicBoonDropMetaUpgrade": ("史诗祝福", "提高史诗祝福出现率"),
    "MetaUpgradeStrikeThroughShrineUpgrade": ("穿透打击", "攻击贯穿敌人"),
    "HarpyDifficultyShrineUpgrade": ("哈耳庇厄强化", "提高哈耳庇厄难度"),
    "NoInvulnerabilityShrineUpgrade": ("禁用无敌帧", "关闭受伤无敌时间"),
}

# 成就的功能说明（依据 CompleteGameStateRequirements 的条件推断）
ACH_DESC = {
    "AchFoundKeepsakes": "给所有 NPC 送过一次蜜酒（拿齐信物）",
    "AchMaxedAnyAspect": "把任意一个武器形态升到满级",
    "AchClearRun4thAspect": "用第四形态通关一次",
    "AchUnlockedAllWeapons": "解锁全部武器",
    "AchUnlockedAllAspects": "解锁全部武器形态",
    "AchPickedManyBoons": "在一局内拿到大量祝福",
    "AchManyCosmetics": "购买大量冥府装饰",
}


def translate_flat(flat):
    if not isinstance(flat, list):
        return flat
    out = []
    for line in flat:
        if not isinstance(line, str):
            out.append(line)
            continue
        m = re.match(r'^(\s*)(?:▸|·)?\s*([A-Z][A-Za-z0-9_]*)\s*:\s*(.+)$', line)
        if m:
            indent, field, value = m.group(1), m.group(2), m.group(3)
            T = {
                "RequiredMinMaxedWeaponEnchantments": "已升满的武器形态数量必须 ≥",
                "RequiredAnyOtherTextLines": "下列对话听过任意一条即可",
                "RequiredAccumulatedMetaPoints": "累计黑暗必须 ≥",
                "RequiredMetaUpgradeStageUnlocked": "这个升级的阶段必须解锁到",
                "RequiredAllMetaUpgradesInvestment": "虚空之镜总投资必须 ≥",
                "RequiredMinWeaponUpgrades": "本局锤子升级数必须 ≥",
            }
            if field in T:
                vals = "、".join(x.strip() for x in value.split(",") if x.strip())
                out.append(f"{indent}▸ {T[field]}：{vals}")
                continue
        out.append(line)
    return out


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    fixed = 0

    for g in lib:
        for rid, r in lib[g].items():
            t = (r.get("title") or "").strip()
            if not re.fullmatch(r"[A-Za-z0-9_]+", t):
                continue

            # 1) 虚空之镜升级
            if t in META_FUNC:
                name, func = META_FUNC[t]
                r["title"] = f"{name}（虚空之镜升级 · {t}）"
                r["description"] = f"效果：{func}。注：游戏内该升级的显示名由 UI 层拼装，Lua 文本里没有独立中文条目，所以这里用功能描述代替。"
                r["flat"] = translate_flat(r.get("flat"))
                fixed += 1
                continue

            # 2) 成就
            if t.startswith("Ach"):
                desc = ACH_DESC.get(t, "")
                r["title"] = f"成就 · {t}"
                r["description"] = (desc + "。注：成就显示名由 Steam/Epic 平台提供，"
                                    "游戏 Lua 文本里没有中文条目。") if desc else \
                                   "注：成就显示名由 Steam/Epic 平台提供，游戏 Lua 文本里没有中文条目。"
                r["flat"] = translate_flat(r.get("flat"))
                fixed += 1
                continue

            # 3) 其余（赏金 / 使魔等）
            r["title"] = f"{t}（{r.get('kind','?')}）"
            r["flat"] = translate_flat(r.get("flat"))
            fixed += 1

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 处理 {fixed} 条无中文名条目")
    for g in ("hades1", "hades2"):
        print(f"  {g}: {len(lib.get(g, {}))} 条")


if __name__ == "__main__":
    main()
