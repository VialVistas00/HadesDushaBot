#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
合并术语来源，产出检索器使用的 term_map：
  A. 人工/半人工核心词表（神祇、系统名词、武器、地图 —— 稳定优先）
  B. 从游戏双语文本自动对齐的高置信术语（见 build_terms.py）

产出：index/term_map.json  {"<中文>": ["英文1", "英文2", ...]}
"""
import json
from pathlib import Path

KB = Path(r"D:\数据文件\项目\Hades杜莎bot\hades-kb")
IDX = KB / "index"

# ---------------- A. 核心词表（覆盖真实高频提问） ----------------
CORE = {
    # 神祇 / NPC
    "宙斯": ["Zeus"], "波塞冬": ["Poseidon"], "雅典娜": ["Athena"], "阿佛洛狄忒": ["Aphrodite"],
    "阿芙罗狄蒂": ["Aphrodite"], "阿瑞斯": ["Ares"], "阿尔忒弥斯": ["Artemis"],
    "狄俄尼索斯": ["Dionysus"], "得墨忒耳": ["Demeter"], "德墨忒尔": ["Demeter"],
    "赫尔墨斯": ["Hermes"], "哈迪斯": ["Hades"], "冥王": ["Hades"],
    "扎格列乌斯": ["Zagreus"], "扎格": ["Zagreus"], "墨利诺厄": ["Melinoe"], "墨利": ["Melinoe"],
    "赫卡忒": ["Hecate"], "涅墨西斯": ["Nemesis"], "克罗诺斯": ["Chronos"],
    "塞壬": ["Scylla"], "斯库拉": ["Scylla"], "波吕斐摩斯": ["Polyphemus"],
    "普罗米修斯": ["Prometheus"], "赫拉克勒斯": ["Heracles"], "厄里斯": ["Eris"],
    "摩罗斯": ["Moros"], "伊卡洛斯": ["Icarus"], "奥德修斯": ["Odysseus"],
    "塞勒涅": ["Selene"], "阿波罗": ["Apollo"], "赫菲斯托斯": ["Hephaestus"],
    "赫斯提亚": ["Hestia"], "杜莎": ["Dusa"], "美杜莎": ["Dusa"],
    "塔纳托斯": ["Thanatos"], "墨盖拉": ["Megaera"], "阿喀琉斯": ["Achilles"],
    "倪克斯": ["Nyx"], "俄耳甫斯": ["Orpheus"], "西西弗斯": ["Sisyphus"],
    "忒修斯": ["Theseus"], "卡俄斯": ["Chaos"], "混沌": ["Chaos"],
    "珀耳塞福涅": ["Persephone"], "阿拉克涅": ["Arachne"], "美狄亚": ["Medea"],
    "忒耳普西科瑞": ["Terpsichore"], "海伦": ["Helen"], "阿伽门农": ["Agamemnon"],
    "提丰": ["Typhon"], "癸干忒斯": ["Gigante"], "喀戎": ["Charon"],
    "刻耳柏洛斯": ["Cerberus"], "许普诺斯": ["Hypnos"], "欧律狄刻": ["Eurydice"],
    "帕特罗克洛斯": ["Patroclus"], "欧律诺墨": ["Eurynome"], "厄庇俄涅": ["Epione"],
    "奥德修": ["Odysseus"], "珀尔修": ["Perseus"], "喀耳刻": ["Circe"],
    # 系统名词
    "祝福": ["Trait", "Boon"], "恩赐": ["Boon", "Trait"], "天赋": ["Trait"],
    "稀有度": ["Rarity"], "品质": ["Rarity"], "普通": ["Common"], "稀有": ["Rare"],
    "史诗": ["Epic"], "传说": ["Heroic", "Legendary"], "英雄": ["Heroic"],
    "双双": ["Duo"], "对决": ["Duo"], "传奇": ["Legendary"], "双重祝福": ["Duo"],
    "信物": ["Keepsake"], "铭文": ["Keepsake"], "蜜露": ["Nectar"], "仙酒": ["Ambrosia"],
    "骨头": ["Bones"], "冥币": ["Currency", "Money"], "宝石": ["Gem", "Gems"],
    "钻石": ["Diamond"], "暗物质": ["Darkness"], "灰烬": ["Ashes"], "污泥": ["Psyche"],
    "命运卡片": ["Fate", "Card"], "卡牌": ["Card"], "奥秘卡": ["Arcana", "Card"],
    "热度": ["Heat"], "契约": ["Pact"], "誓约": ["Pact"], "调整": ["Pact"],
    "成就": ["Achievement"], "图鉴": ["Codex"], "法典": ["Codex"], "图鉴书": ["Codex"],
    "房间": ["Room"], "关卡": ["Room"], "区域": ["Biome"], "地形": ["Biome"],
    "事件": ["Encounter"], "遭遇": ["Encounter"], "对话": ["Dialogue", "TextLine"],
    "敌人": ["Enemy"], "怪物": ["Enemy", "Unit"], "首领": ["Boss"], "头目": ["Boss"],
    "道具": ["Loot", "Item"], "奖励": ["Reward"], "商店": ["Shop", "Store"],
    "升级": ["Upgrade"], "改造": ["Upgrade"], "强化": ["Upgrade"], "锻造": ["Forge"],
    "任务": ["Quest"], "目标": ["Objective"], "存档": ["Save", "GameState"],
    "伤害": ["Damage"], "暴击": ["Crit"], "无敌": ["Invulnerable"],
    "冷却": ["Cooldown"], "范围": ["Radius", "Range"], "概率": ["Chance"],
    "混沌祝福": ["ChaosTrait", "Chaos"], "赫尔墨斯祝福": ["HermesUpgrade"],
    "深渊祝福": ["Chaos"], "回声": ["Echo"], "回响": ["Echo"],
    "天命": ["Fate"], "宿命": ["Fate"], "命运三女神": ["Fate", "Moirai"],
    "外衣": ["Suit", "Coat"], "披风": ["Cloak"], "面具": ["Mask"],
    "月相": ["Lunar", "Moon"], "月亮": ["Moon", "Lunar"],
    # 武器 / 招式
    "剑": ["Sword", "Blade"], "冥河之剑": ["Sword"], "弓": ["Bow"], "月石之弓": ["Bow"],
    "盾": ["Shield", "Aegis"], "埃癸斯": ["Aegis", "Shield"], "矛": ["Spear"],
    "拳": ["Fist", "Malphon"], "炮": ["Rail", "Exagryph"], "斧": ["Axe", "Labrys"],
    "双刃": ["Blades", "SisterBlades"], "魔杖": ["Staff"], "银颅": ["Skull"],
    "斗篷": ["Cloak", "Suit"], "火炬": ["Flames", "Torch"], "月牙斧": ["Axe"],
    "黑外套": ["BlackCoat", "Coat"], "刀": ["Blade", "Dagger"], "匕首": ["Dagger"],
    "普攻": ["Weapon", "Attack"], "攻击": ["Attack", "Weapon"], "特殊": ["Special"],
    "投掷": ["Cast"], "蓄力": ["ChargedAttack", "Charged"], "冲刺": ["Dash"],
    "冲刺攻击": ["DashAttack"], "召唤": ["Summon"], "召唤技": ["Summon"],
    "奥义": ["Omega", "Enhanced"], "增强": ["Enhanced", "Omega"], "欧米伽": ["Omega"],
    "法力": ["Mana"], "魔法": ["Mana"], "血量": ["Health"], "生命": ["Health"],
    "护甲": ["Armor"], "护盾": ["Shield"],
    # 地图
    "塔耳塔洛斯": ["Tartarus"], "塔耳塔罗斯": ["Tartarus"], "阿斯福德": ["Asphodel"],
    "极乐世界": ["Elysium"], "斯堤克斯": ["Styx"], "地面": ["Surface"],
    "厄瑞玻斯": ["Erebus"], "俄刻阿诺斯": ["Oceanus"], "哀悼之地": ["MourningFields"],
    "厄菲拉": ["Ephyra"], "塔萨利": ["Thessaly"], "奥林匹斯": ["Olympus"],
    "冥府": ["Hades", "Hub"], "冥界": ["Underworld"],
    # 常见祝福 / 效果名（中→英）
    "闪电球": ["Lightning", "Bolt"], "雷击": ["Lightning"], "雷暴": ["Lightning"],
    "高压": ["HighVoltage"], "冲击波": ["Shockwave"], "浪潮": ["Wave"],
    "狂潮": ["Tidal", "Wave"], "海啸": ["Tsunami"], "霜冻": ["Frost"],
    "冰霜": ["Frost"], "凛冬": ["Blizzard", "Frost"], "火": ["Fire", "Burn"],
    "灼烧": ["Burn", "Scorch"], "燃烧": ["Burn"], "毒": ["Poison"], "中毒": ["Poison"],
    "虚弱": ["Weak"], "虚弱状态": ["Weak"], "破甲": ["Rupture"], "流血": ["Bleed"],
    "眩晕": ["Stun"], "减速": ["Slow"], "沉默": ["Silence"], "恐惧": ["Fear"],
    "吸血": ["Leech", "Lifesteal"], "反伤": ["Retaliate"], "格挡": ["Block"],
    "闪避": ["Dodge"], "穿透": ["Pierce"],
}


def main():
    auto_path = IDX / "term_map.auto.json"
    if auto_path.exists():
        auto = json.loads(auto_path.read_text(encoding="utf-8"))
    else:
        auto = {}

    merged = {}
    # B 先铺底
    for k, v in auto.items():
        merged[k] = list(v)
    # A 覆盖（核心词表优先）
    for k, v in CORE.items():
        cur = merged.get(k, [])
        out = list(v)
        for x in cur:
            if x not in out:
                out.append(x)
        merged[k] = out[:6]

    (IDX / "term_map.json").write_text(
        json.dumps(merged, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"[OK] 合并术语 {len(merged)} 条 (核心 {len(CORE)} + 自动 {len(auto)})")
    for k in ("宙斯", "祝福", "稀有度", "银颅", "奥义", "闪电", "召唤"):
        print(f"   {k} -> {merged.get(k)}")


if __name__ == "__main__":
    main()
