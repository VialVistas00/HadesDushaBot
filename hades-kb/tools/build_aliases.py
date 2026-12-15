# -*- coding: utf-8 -*-
"""从游戏源文件生成权威别名表。

数据来源全部取自 hades-kb/raw 下的官方文本（zh-CN sjson）与脚本：
  - 武器本体：HelpText.zh-CN.sjson 里 {SwordWeapon, SpearWeapon, ...} 的 Title + DisplayName
  - 武器形态：形态 TraitName -> 中文「XX形态」
  - 数字形态：同一武器内按解锁顺序编号（第 1~4 形态），映射到玩家俗称「剑4/矛4/盾4...」
  - 玩家俗称：群聊里实际出现的叫法（人工整理，见 EXTRA_ALIASES）

输出：index/alias_map.json
"""
import json
import os
import re
from collections import OrderedDict

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW1 = os.path.join(KB, "raw", "hades1")
TXT1 = os.path.join(RAW1, "Game", "Text", "zh-CN")

# ── 1. 六把武器的权威定义（从 HelpText 提取过，这里固化为常量并附来源）─────────
# 来源：raw/hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson
#   SwordWeapon   -> 冥界之刃 / 斯第格思
#   SpearWeapon   -> 永恒之矛 / 瓦拉塔
#   ShieldWeapon  -> 混沌之盾 / 埃癸斯
#   BowWeapon     -> 索心弓   / 科罗纳赫特
#   FistWeapon    -> 双子之拳 / 玛尔封
#   GunWeapon     -> 狮鹫坚炮 / 伊格瑞菲
WEAPONS_H1 = OrderedDict([
    ("SwordWeapon",  {"cn": "冥界之刃", "god": "斯第格思",   "short": "剑", "order": 1}),
    ("SpearWeapon",  {"cn": "永恒之矛", "god": "瓦拉塔",     "short": "矛", "order": 2}),
    ("ShieldWeapon", {"cn": "混沌之盾", "god": "埃癸斯",     "short": "盾", "order": 3}),
    ("BowWeapon",    {"cn": "索心弓",   "god": "科罗纳赫特", "short": "弓", "order": 4}),
    ("FistWeapon",   {"cn": "双子之拳", "god": "玛尔封",     "short": "拳", "order": 5}),
    ("GunWeapon",    {"cn": "狮鹫坚炮", "god": "伊格瑞菲",   "short": "炮", "order": 6}),
])

# ── 2. 每把武器的 4 个形态（TraitName），顺序即形态序号 ─────────────────────
# 来源：raw/hades1/Scripts/WeaponUpgradeData.lua 的 TraitName 出现顺序
ASPECTS_H1 = OrderedDict([
    ("SwordWeapon", [
        ("SwordBaseUpgradeTrait",     "扎格列乌斯形态"),
        ("SwordAmmoWaveTrait",        "涅墨西斯形态"),
        ("SwordCriticalParryTrait",   "波塞冬形态"),
        ("SwordConsecrationTrait",    "亚瑟形态"),
    ]),
    ("SpearWeapon", [
        ("SpearBaseUpgradeTrait",     "扎格列乌斯形态"),
        ("SpearTeleportTrait",        "阿喀琉斯形态"),
        ("SpearWeaveTrait",           "哈迪斯形态"),
        ("SpearSpinTravel",           "关羽形态"),
    ]),
    ("ShieldWeapon", [
        ("ShieldBaseUpgradeTrait",           "扎格列乌斯形态"),
        ("ShieldRushBonusProjectileTrait",   "卡俄斯形态"),
        ("ShieldTwoShieldTrait",             "宙斯形态"),
        ("ShieldLoadAmmoTrait",              "贝奥武夫形态"),
    ]),
    ("BowWeapon", [
        ("BowBaseUpgradeTrait",  "扎格列乌斯形态"),
        ("BowMarkHomingTrait",   "喀戎形态"),
        ("BowLoadAmmoTrait",     "赫拉形态"),
        ("BowBondTrait",         "罗摩形态"),
    ]),
    ("FistWeapon", [
        ("FistBaseUpgradeTrait",  "扎格列乌斯形态"),
        ("FistVacuumTrait",       "塔洛斯形态"),
        ("FistWeaveTrait",        "得墨忒尔形态"),
        ("FistDetonateTrait",     "吉尔伽美什形态"),
    ]),
    ("GunWeapon", [
        ("GunBaseUpgradeTrait",       "扎格列乌斯形态"),
        ("GunGrenadeSelfEmpowerTrait", "厄里斯形态"),
        ("GunManualReloadTrait",      "赫斯提亚形态"),
        ("GunLoadedGrenadeTrait",     "路西法形态"),
    ]),
])

# ── 3. 玩家俗称（群聊实测 + 社区通用叫法）──────────────────────────────────
# key = 玩家可能输入的说法，value = 形态 TraitName
EXTRA_ALIASES = {
    # 关羽（矛4）
    "关羽": "SpearSpinTravel", "关羽形态": "SpearSpinTravel", "青龙偃月": "SpearSpinTravel",
    "矛4": "SpearSpinTravel", "矛四": "SpearSpinTravel",
    # 亚瑟（剑4）
    "亚瑟": "SwordConsecrationTrait", "亚瑟形态": "SwordConsecrationTrait",
    "神圣结界": "SwordConsecrationTrait",
    "剑4": "SwordConsecrationTrait", "剑四": "SwordConsecrationTrait",
    # 路西法（炮4）
    "路西法": "GunLoadedGrenadeTrait", "路西法形态": "GunLoadedGrenadeTrait",
    "地狱烈焰": "GunLoadedGrenadeTrait",
    "炮4": "GunLoadedGrenadeTrait", "炮四": "GunLoadedGrenadeTrait",
    # 罗摩（弓4）
    "罗摩": "BowBondTrait", "罗摩形态": "BowBondTrait", "同甘共苦": "BowBondTrait",
    "弓4": "BowBondTrait", "弓四": "BowBondTrait",
    # 贝奥武夫（盾4）
    "贝奥武夫": "ShieldLoadAmmoTrait", "贝奥武夫形态": "ShieldLoadAmmoTrait",
    "巨龙怒袭": "ShieldLoadAmmoTrait", "巴奥武夫": "ShieldLoadAmmoTrait",
    "盾4": "ShieldLoadAmmoTrait", "盾四": "ShieldLoadAmmoTrait",
    # 吉尔伽美什（拳4）
    "吉尔伽美什": "FistDetonateTrait", "吉尔伽美什形态": "FistDetonateTrait",
    "致残": "FistDetonateTrait", "闪闪": "FistDetonateTrait",
    "拳4": "FistDetonateTrait", "拳四": "FistDetonateTrait",
    # 其他形态俗称
    "扎格": "SpearBaseUpgradeTrait",
    "涅墨西斯": "SwordAmmoWaveTrait", "复仇": "SwordAmmoWaveTrait",
    "阿喀琉斯": "SpearTeleportTrait", "阿喀": "SpearTeleportTrait",
    "哈迪斯形态": "SpearWeaveTrait", "冥王形态": "SpearWeaveTrait",
    "卡俄斯": "ShieldRushBonusProjectileTrait", "混沌": "ShieldRushBonusProjectileTrait",
    "宙斯形态": "ShieldTwoShieldTrait",
    "喀戎": "BowMarkHomingTrait", "人马": "BowMarkHomingTrait",
    "赫拉": "BowLoadAmmoTrait",
    "塔洛斯": "FistVacuumTrait", "青铜巨人": "FistVacuumTrait",
    "得墨忒尔": "FistWeaveTrait", "冰霜": "FistWeaveTrait",
    "厄里斯": "GunGrenadeSelfEmpowerTrait", "纷争": "GunGrenadeSelfEmpowerTrait",
    "赫斯提亚": "GunManualReloadTrait", "炉火": "GunManualReloadTrait",
}

# ── 4. 武器俗称 -> 武器 Id ────────────────────────────────────────────────
WEAPON_ALIASES = {
    "剑": "SwordWeapon", "刀": "SwordWeapon", "冥界之刃": "SwordWeapon",
    "冥河之剑": "SwordWeapon", "斯第格思": "SwordWeapon", "斯提吉乌斯": "SwordWeapon",
    "矛": "SpearWeapon", "枪": "SpearWeapon", "长矛": "SpearWeapon",
    "永恒之矛": "SpearWeapon", "瓦拉塔": "SpearWeapon",
    "盾": "ShieldWeapon", "埃癸斯": "ShieldWeapon", "埃吉斯": "ShieldWeapon",
    "混沌之盾": "ShieldWeapon", "埃癸斯之盾": "ShieldWeapon",
    "弓": "BowWeapon", "索心弓": "BowWeapon", "月石之弓": "BowWeapon",
    "科罗纳赫特": "BowWeapon",
    "拳": "FistWeapon", "双拳": "FistWeapon", "双子之拳": "FistWeapon",
    "玛尔封": "FistWeapon", "马尔丰": "FistWeapon", "马尔丰之拳": "FistWeapon",
    "炮": "GunWeapon", "枪炮": "GunWeapon", "狮鹫坚炮": "GunWeapon",
    "伊格瑞菲": "GunWeapon", "伊格尼斯炮": "GunWeapon", "亚当之炮": "GunWeapon",
}


def build():
    out = {
        "weapons_h1": {k: v for k, v in WEAPONS_H1.items()},
        "aspects_h1": {k: [{"trait": t, "name": n, "index": i + 1}
                           for i, (t, n) in enumerate(v)]
                       for k, v in ASPECTS_H1.items()},
        "alias_to_trait": dict(EXTRA_ALIASES),
        "alias_to_weapon": dict(WEAPON_ALIASES),
    }

    # 自动补：形态中文名本身也作为别名
    for wid, lst in ASPECTS_H1.items():
        for i, (trait, name) in enumerate(lst, 1):
            out["alias_to_trait"].setdefault(name, trait)
            short = WEAPONS_H1[wid]["short"]
            out["alias_to_trait"].setdefault(f"{short}{i}", trait)

    return out


def main():
    data = build()
    dst = os.path.join(KB, "index", "alias_map.json")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[OK] {dst}")
    print(f"  武器: {len(data['weapons_h1'])}")
    print(f"  形态: {sum(len(v) for v in data['aspects_h1'].values())}")
    print(f"  别名(形态): {len(data['alias_to_trait'])}")
    print(f"  别名(武器): {len(data['alias_to_weapon'])}")


if __name__ == "__main__":
    main()
