# -*- coding: utf-8 -*-
"""把 recipe_lib.json 里 flat 字段残留的原始 SJSON 字段名翻译成人话。

问题来源：gen_recipes.py 直接输出了 `RequiredXxx: value` 形式，
模型看不懂这些字段名，只能回「资料库里没写明」。

本脚本做两件事：
  1. 把 `RequiredXxx: value` 翻译成中文描述
  2. 把裸 ID（如 SwordWeapon、Cosmetic_Xxx）转成可读形式

翻译表按 Hades I / II 的 GameStateRequirements 字段整理。
"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

# ── 字段翻译表 ─────────────────────────────────────────────────────────────
TRANSLATE = {
    # 对话/剧情
    "RequiredTextLines": "必须先听过这些对话",
    "RequiredAnyTextLines": "下列对话听过任意一条即可",
    "RequiredFalseTextLines": "这些对话必须【没听过】",
    "RequiredFalseTextLinesThisRun": "本局必须【没听过】这些对话",
    "RequiredFalseTextLinesThisRoom": "本房间必须【没听过】这些对话",
    "RequiredFalseQueuedTextLines": "这些对话必须【没在待播队列里】",
    "RequiredPlayed": "必须播放过这段语音",
    "RequiredFalsePlayed": "必须【没播放过】这段语音",
    "RequiredFalsePlayedThisRoom": "本房间必须【没播放过】这段语音",
    "RequiredQueuedTextLines": "这些对话必须在待播队列里",
    "RequiredTextLinesThisRun": "本局必须听过这些对话",

    # 房间/区域
    "RequiredSeenRooms": "必须先到过这些房间",
    "RequiredFalseSeenRoomThisRun": "本局必须【没到过】这个房间",
    "RequiredAnyRoomsLastRun": "上一局到过这些房间中任意一个",
    "RequiredSeenRoomThisRun": "本局必须到过这个房间",

    # 游戏状态
    "RequiredSourceValueFalse": "来源对象这个属性必须【为假】",
    "RequiredSourceValueTrue": "来源对象这个属性必须【为真】",
    "RequiredSourceValue": "来源对象这个属性必须满足",

    # 外观/装饰
    "RequiredCosmetics": "必须先买过这些装饰",
    "RequiredAnyCosmetics": "这些装饰买过任意一个即可",
    "RequiredFalseCosmetics": "这些装饰必须【没买过】",
    "RequiredCosmeticsAdded": "必须已添加这些装饰",
    "RequiredNumCosmetics": "已购买装饰数量必须达到",

    # 资源/货币
    "RequiredMinTotalCaughtFish": "累计钓鱼数量必须达到",
    "RequiredMinSuperLockKeysSpentOnWeapon": "这把武器上花掉的泰坦之血必须达到",
    "RequiredAllMetaUpgradesInvestment": "虚空之镜的投资等级必须达到",

    # 升级/形态
    "RequiredMetaUpgradeStageUnlocked": "虚空之镜这个升级的阶段必须解锁到",
    "RequiredMetaUpgradeSelected": "必须选中了这个虚空之镜升级",
    "RequiredInactiveMetaUpgrade": "这个虚空之镜升级必须【未激活】",
    "RequiredMinMaximumLastStands": "最大死亡 defiance 次数必须达到",
    "RequiredUpgradeableGodTraits": "可升级的祝福数量必须达到",
    "RequiredMinUnlockedWeaponEnchantments": "已解锁的武器形态总数必须 ≥",
    "RequiredInvestmentTraitName": "必须已在这项上投入升级",

    # 进度
    "RequiredCompletedRuns": "通关次数必须达到",
    "RequiredMinQuestsComplete": "完成的任务数必须 ≥",
    "RequiredMinUniqueGodTraitsTaken": "拿过的不同神明祝福数必须 ≥",

    # 环境
    "RequiredAmbientTrackNameMatch": "环境音乐必须匹配",
    "RequiredFalseAmbientTrackNameMatch": "环境音乐必须【不匹配】",

    # 其他常见
    "RequiredFalseTextLinesThisRoomOnly": "本房间必须【没听过】这些对话",
    "RequiredMinRuns": "游玩局数必须 ≥",
    "RequiredFalseMetaUpgradeSelected": "这个虚空之镜升级必须【未选中】",
    "RequiredWeaponUnlocked": "必须已解锁这把武器",
    "RequiredAnyWeaponAspects": "这些武器形态解锁任意一个即可",
    "RequiredMinTraitRarity": "祝福稀有度必须达到",
    "RequiredGodTraitCount": "某位神的祝福数量必须达到",
    "RequiredMaxHealth": "最大生命值必须 ≥",
    "RequiredMinHealth": "当前生命值必须 ≥",
    "RequiredFalseUsed": "必须【未使用】过",
    "RequiredUsed": "必须使用过",
    "RequiredAnyMetaUpgrades": "这些虚空之镜升级解锁任意一个即可",
}


def humanize_value(v: str) -> str:
    """把值里的 ID 转成可读形式。"""
    v = v.strip()
    # Cosmetic_Xxx -> 装饰名
    if v.startswith("Cosmetic_"):
        return v[len("Cosmetic_"):]
    # Trait 类
    if re.fullmatch(r"[A-Za-z0-9_]+(Trait|Aspect)", v):
        return v
    return v


def translate_line(line: str):
    """翻译一行 `RequiredXxx: value` 形式的文本，返回 (是否翻译, 新文本)。"""
    m = re.match(r'^(\s*)(?:▸|·)?\s*([A-Z][A-Za-z0-9_]*)\s*:\s*(.+)$', line)
    if not m:
        return False, line
    indent, field, value = m.group(1), m.group(2), m.group(3)
    if field not in TRANSLATE:
        return False, line
    label = TRANSLATE[field]
    vals = [humanize_value(x) for x in value.split(",") if x.strip()]
    pretty = "、".join(vals)
    return True, f"{indent}▸ {label}：{pretty}"


def fix_flat(flat):
    if not isinstance(flat, list):
        return flat, 0
    changed = 0
    out = []
    for line in flat:
        if not isinstance(line, str):
            out.append(line)
            continue
        ok, new = translate_line(line)
        if ok and new != line:
            changed += 1
            out.append(new)
        else:
            out.append(line)
    return out, changed


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    total = 0
    touched = 0

    for g in lib:
        for rid, r in lib[g].items():
            new_flat, n = fix_flat(r.get("flat"))
            if n:
                r["flat"] = new_flat
                total += n
                touched += 1

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 翻译 flat 行 {total} 处，涉及 {touched} 个条目")


if __name__ == "__main__":
    main()
