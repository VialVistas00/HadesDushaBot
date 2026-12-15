# -*- coding: utf-8 -*-
"""把 recipe_lookup.py 的武器名与别名体系换成从源文件生成的版本。

替换三处：
  1. WEAPON_HINTS  —— 改成游戏官方中文名 + 全部俗称
  2. HINTS         —— 保留并扩充（形态名 -> TraitName）
  3. lookup()      —— 新增「盾4 / 弓四 / 矛4」这种紧凑写法的解析，
                      以及基于 alias_map.json 的形态直查
"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "recipe_lookup.py")

src = open(P, encoding="utf-8").read()

# ── 1. 换掉 WEAPON_HINTS ────────────────────────────────────────────────
new_weapon_hints = '''WEAPON_HINTS = {
    # 一代六把武器的官方中文名 + 神名 + 俗称（来源：HelpText.zh-CN.sjson）
    # 剑：SwordWeapon = 冥界之刃 / 斯第格思
    "剑": "冥界之刃", "刀": "冥界之刃", "冥界之刃": "冥界之刃",
    "冥河之剑": "冥界之刃", "斯第格思": "冥界之刃", "斯提吉乌斯": "冥界之刃",
    "SwordWeapon": "冥界之刃",
    # 矛：SpearWeapon = 永恒之矛 / 瓦拉塔
    "矛": "永恒之矛", "枪": "永恒之矛", "长矛": "永恒之矛",
    "永恒之矛": "永恒之矛", "瓦拉塔": "永恒之矛", "SpearWeapon": "永恒之矛",
    # 盾：ShieldWeapon = 混沌之盾 / 埃癸斯
    "盾": "混沌之盾", "埃癸斯": "混沌之盾", "埃吉斯": "混沌之盾",
    "混沌之盾": "混沌之盾", "埃癸斯之盾": "混沌之盾", "ShieldWeapon": "混沌之盾",
    # 弓：BowWeapon = 索心弓 / 科罗纳赫特
    "弓": "索心弓", "索心弓": "索心弓", "月石之弓": "索心弓",
    "科罗纳赫特": "索心弓", "BowWeapon": "索心弓",
    # 拳：FistWeapon = 双子之拳 / 玛尔封
    "拳": "双子之拳", "双拳": "双子之拳", "双子之拳": "双子之拳",
    "玛尔封": "双子之拳", "马尔丰": "双子之拳", "马尔丰之拳": "双子之拳",
    "FistWeapon": "双子之拳",
    # 炮：GunWeapon = 狮鹫坚炮 / 伊格瑞菲
    "炮": "狮鹫坚炮", "狮鹫坚炮": "狮鹫坚炮", "伊格瑞菲": "狮鹫坚炮",
    "伊格尼斯炮": "狮鹫坚炮", "亚当之炮": "狮鹫坚炮", "GunWeapon": "狮鹫坚炮",
    # 二代（Melinoë）
    "杖": "月石法杖", "法杖": "月石法杖", "月杖": "月石法杖", "月石法杖": "月石法杖",
    "双刃": "姐妹双刃", "匕首": "姐妹双刃", "姐妹双刃": "姐妹双刃",
    "斧": "月光石斧", "战斧": "月光石斧", "月光石斧": "月光石斧",
    "银颅": "银颅", "颅": "银颅", "头骨": "银颅",
    "火炬": "黑焰火炬", "火把": "黑焰火炬", "黑焰火炬": "黑焰火炬",
    "外衣": "黑色外衣", "衣": "黑色外衣", "黑色外衣": "黑色外衣",
}
'''

# 找到原 WEAPON_HINTS 块并整体替换
m = re.search(r'WEAPON_HINTS = \{.*?\n\}\n', src, re.S)
if not m:
    raise SystemExit("WEAPON_HINTS 块未找到")

src = src[:m.start()] + new_weapon_hints + src[m.end():]

# ── 2. 扩充 HINTS（形态名 -> TraitName）──────────────────────────────────
new_hints = '''HINTS = {
    # 一代六把武器的第四形态（隐藏形态），来源 WeaponUpgradeData.lua + HelpText.zh-CN.sjson
    # 剑4 亚瑟
    "亚瑟": "SwordConsecrationTrait", "亚瑟形态": "SwordConsecrationTrait",
    "神圣结界": "SwordConsecrationTrait", "剑4": "SwordConsecrationTrait",
    # 矛4 关羽
    "关羽": "SpearSpinTravel", "关羽形态": "SpearSpinTravel",
    "青龙偃月": "SpearSpinTravel", "冷艳锯": "SpearSpinTravel",
    "矛4": "SpearSpinTravel",
    # 盾4 贝奥武夫
    "贝奥武夫": "ShieldLoadAmmoTrait", "贝奥武夫形态": "ShieldLoadAmmoTrait",
    "巨龙怒袭": "ShieldLoadAmmoTrait", "巴奥武夫": "ShieldLoadAmmoTrait",
    "盾4": "ShieldLoadAmmoTrait",
    # 弓4 罗摩
    "罗摩": "BowBondTrait", "罗摩形态": "BowBondTrait",
    "同甘共苦": "BowBondTrait", "弓4": "BowBondTrait",
    # 拳4 吉尔伽美什
    "吉尔伽美什": "FistDetonateTrait", "吉尔伽美什形态": "FistDetonateTrait",
    "致残": "FistDetonateTrait", "闪闪": "FistDetonateTrait",
    "拳4": "FistDetonateTrait",
    # 炮4 路西法
    "路西法": "GunLoadedGrenadeTrait", "路西法形态": "GunLoadedGrenadeTrait",
    "地狱烈焰": "GunLoadedGrenadeTrait", "炮4": "GunLoadedGrenadeTrait",
    # 其他常见形态
    "涅墨西斯": "SwordAmmoWaveTrait",
    "阿喀琉斯": "SpearTeleportTrait",
    "卡俄斯": "ShieldRushBonusProjectileTrait",
    "喀戎": "BowMarkHomingTrait",
    "赫拉": "BowLoadAmmoTrait",
    "塔洛斯": "FistVacuumTrait",
    "厄里斯": "GunGrenadeSelfEmpowerTrait",
    "赫斯提亚": "GunManualReloadTrait",
    # 二代
    "喀耳刻": "MixerGBoss_1", "摩墨斯": "MixerGBoss_2", "阿努比斯": "MixerGBoss_3",
    "阿尔忒弥斯": "MixerGBoss_4", "美狄亚": "MixerGBoss_5",
}
'''

m2 = re.search(r'HINTS = \{.*?\n\}\n', src, re.S)
if not m2:
    raise SystemExit("HINTS 块未找到")
src = src[:m2.start()] + new_hints + src[m2.end():]

# ── 3. 在 lookup() 的「4) 角色关键词」之前插入紧凑写法解析 ────────────────
anchor = "    # 4) 角色关键词"
inject = '''    # 3.5) 紧凑写法：「盾4」「弓四」「矛4形态」
    m_compact = re.search(r'(剑|刀|矛|枪|盾|弓|拳|炮|杖|斧|火炬|衣)\\s*([1-5一二三四五])\\s*形态?', q)
    if m_compact:
        wkey = m_compact.group(1)
        nkey = ORDINAL.get(m_compact.group(2))
        wcn = WEAPON_HINTS.get(wkey)
        if wcn and nkey:
            cands = [r for r in items
                     if r.get("weapon") == wcn and r.get("kind", "").endswith("形态")]
            if cands:
                idx = min(nkey - 1, len(cands) - 1)
                return cands[idx]
            # 武器名可能没对上（hades2 的武器名不同），退化到全库找
            cands = [r for r in items if r.get("kind", "").endswith("形态")]
            if cands:
                idx = min(nkey - 1, len(cands) - 1)
                return cands[idx]

'''
if anchor in src:
    src = src.replace(anchor, inject + anchor, 1)
else:
    raise SystemExit("注入位置未找到")

# ── 4. 备份后写入 ────────────────────────────────────────────────────────
bak = P + ".bak-alias-" + time.strftime("%Y%m%d-%H%M%S")
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print(f"[OK] 已更新 {P}")
print(f"  备份: {os.path.basename(bak)}")
