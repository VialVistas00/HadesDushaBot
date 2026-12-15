#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
解锁配方查询 —— 只读 recipe_lib.json（约 620KB），不做任何递归计算。
服务器内存友好：单次查询约 10MB。

支持：
  精确 ID     SpearSpinTravel
  中文标题    关羽形态 / 喀耳刻形态
  口语        矛的第四形态 / 关羽怎么解锁
  类别检索    "武器形态都有哪些解锁条件"
  模糊        只说"关羽"
"""
import json, os, re
from pathlib import Path

KB = Path(os.environ.get("HADES_KB_DIR") or Path(__file__).resolve().parent.parent)
LIB_PATH = Path(os.environ.get("HADES_RECIPE_LIB", str(KB / "index" / "recipe_lib.json")))

_LIB = None

# 口语关键词 → 实体 ID
HINTS = {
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
    "涅墨西斯": "SwordCriticalParryTrait",   # 原 SwordAmmoWaveTrait 是源码里 -- 注释掉的废弃名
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

WEAPON_HINTS = {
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

ORDINAL = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
           "1": 1, "2": 2, "3": 3, "4": 4, "5": 5}

# 一代六武器：官方全名 -> title 里的单字前缀
_SHORT = {
    "冥界之刃": "剑", "永恒之矛": "矛", "混沌之盾": "盾",
    "索心弓": "弓", "双子之拳": "拳", "狮鹫坚炮": "炮",
}
_TITLE_WN = re.compile(r'^\s*([剑矛盾弓拳炮])\s*([1-4一二三四])\s*=')


def _by_title_weapon_num(items, wkey, num):
    """按条目 title 的「盾2 = ...」前缀精确对武器+序号。

    merge_faq.py 合并进来的条目 weapon 字段一律是 None，所以不能靠
    r["weapon"] 过滤；也不能「从全库形态条目里取第 N 个」（那会张冠李戴）。
    """
    if not num:
        return None
    short = _SHORT.get(wkey)
    if not short and wkey in ("剑", "矛", "盾", "弓", "拳", "炮"):
        short = wkey
    if not short:
        return None
    for r in items:
        m = _TITLE_WN.match(r.get("title") or "")
        if m and m.group(1) == short and ORDINAL.get(m.group(2)) == num:
            return r
    return None


# 敌人/怪物词：问题里出现这些说明问的是敌人，不是武器形态
ENEMY_WORDS = ["手", "怪", "兵", "敌人", "头", "虫", "兽", "骑士", "卫兵", "Boss", "boss"]

# 招式/数值词：出现这些说明问的是某个招式的细节，不是「这武器有哪些形态」
MOVE_WORDS = ["特攻", "特殊", "普攻", "攻击", "投弹", "冲刺", "伤害",
              "效果", "数值", "倍率", "怎么打", "流派", "配装", "Build"]

KIND_WORDS = ["武器形态", "武器/形态商店", "商店/条件道具", "虚空之镜升级", "奥秘卡",
              "使魔", "使魔商店", "服装", "赏金", "成就", "赠礼/信物", "花园",
              "预言", "遭遇", "消耗品", "世界升级", "图鉴", "资源", "音乐",
              "任务", "目标", "采集", "商店", "地面商店", "条件组"]


def load():
    global _LIB
    if _LIB is None:
        try:
            _LIB = json.loads(LIB_PATH.read_text(encoding="utf-8"))
        except Exception:
            _LIB = {}
    return _LIB


def all_recipes(game=None):
    lib = load()
    out = []
    for g, d in lib.items():
        if game and g != game:
            continue
        for tid, r in d.items():
            out.append({"game": g, "id": tid, **r})
    return out


def _aspect_index(r, all_items):
    """同一武器内按顺序算第几形态。"""
    w = r.get("weapon")
    if not w:
        return None
    same = [x for x in all_items if x.get("weapon") == w and x.get("kind") == r.get("kind")]
    try:
        return same.index(r) + 1
    except ValueError:
        return None


def lookup(query, game=None):
    q = (query or "").strip()
    if not q:
        return None
    items = all_recipes(game)
    if not items:
        return None
    ql = q.lower()

    # 1) 精确 ID
    for r in items:
        if r["id"].lower() == ql:
            return r

    # 3) 别名（最长匹配优先；长度相同时优先「有完整答案」的人工条目）
    best = None
    best_key = (-1, -1)
    for r in items:
        has_answer = 1 if r.get("answer") else 0
        for a in r.get("aliases") or []:
            if not a:
                continue
            if a.lower() in ql:
                key = (len(a), has_answer)
                if key > best_key:
                    best = r
                    best_key = key
    if best:
        return best

    # 2) 标题完全等于 / 包含
    for r in items:
        t = (r.get("title") or "").lower()
        if t and t == ql:
            return r
    for r in items:
        t = (r.get("title") or "").lower()
        if t and t in ql:
            return r

    # 3.5) 紧凑写法：「盾4」「弓四」「矛4形态」
    m_compact = re.search(r'(剑|刀|矛|枪|盾|弓|拳|炮|杖|斧|火炬|衣)\s*([1-5一二三四五])(?:\s*形态)?', q)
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
            # weapon 字段缺失：按 title 的「盾N = ...」精确匹配武器+序号。
            # 绝不能再「从全库形态条目里取第 nkey-1 个」——那会张冠李戴
            # （全库第 1 条是 aspect_map_all，盾4 会答成剑1、弓2 会答成盾2）。
            hit = _by_title_weapon_num(items, wkey, nkey)
            if hit:
                return hit

    # 4) 角色关键词
    for hint, tid in HINTS.items():
        if hint in q:
            for r in items:
                if r["id"] == tid:
                    return r
            # 退化为标题包含
            for r in items:
                if hint in (r.get("title") or ""):
                    return r

    # 5) 武器 + 序号
    weapon = None
    wkey = None
    for w, wcn in WEAPON_HINTS.items():
        if w in q:
            weapon = wcn
            wkey = w
            break
    num = None
    m = re.search(r'第\s*([一二三四五12345])\s*个?\s*形态', q)
    if m:
        num = ORDINAL.get(m.group(1))
    else:
        m2 = re.search(r'([一二三四五12345])\s*形态', q)
        if m2:
            num = ORDINAL.get(m2.group(1))
    if weapon and num:
        # 按武器过滤，形态按"该武器下的解锁顺序"（第4形态通常是有解锁条件的那个）
        cands = [r for r in items
                 if r.get("weapon") == weapon and r.get("kind", "").endswith("形态")
                 and r.get("flat")]
        if not cands:
            cands = [r for r in items if r.get("weapon") == weapon]
        if cands:
            # 第 4 形态 = 有解锁条件的那一个（源码里形态按数组顺序，前3个是基础/改造）
            if num == 4 and len(cands) == 1:
                return cands[0]
            idx = min(num - 1, len(cands) - 1)
            return cands[idx]
        # weapon 字段一律是 None（merge_faq 写死），这里按 title 兜底
        hit = _by_title_weapon_num(items, wkey, num)
        if hit:
            return hit
    if weapon and not num:
        cands = [r for r in items if r.get("weapon") == weapon and r.get("flat")]
        if len(cands) == 1:
            return cands[0]
        # 只报了武器名、没报第几形态：给形态对照总表，让用户看到该武器全部 4 个形态。
        # 两类不抢：
        #   1) 敌人/怪物名（强弓手、弓箭手）—— 拿武器表当敌人答案是错的
        #   2) 招式/数值问题（杖1特攻伤害）—— 问的是招式细节，不是形态清单
        if not any(w in q for w in ENEMY_WORDS) and not any(w in q for w in MOVE_WORDS):
            for r in items:
                if r.get("id") == "aspect_map_all":
                    return r

    # 6) 模糊：标题去掉"形态"后出现在问题里
    for r in items:
        t = r.get("title") or ""
        core = t.replace("形态", "").replace("升级", "").strip()
        if core and len(core) >= 2 and core in q:
            return r
    return None


def by_kind(kind_word, game=None):
    items = all_recipes(game)
    return [r for r in items if kind_word in (r.get("kind") or "")]


def format_recipe(r, verbose=True):
    if not r:
        return None
    head = f"【{r['title']}】"
    extra = []
    if r.get("weapon"):
        extra.append(r["weapon"])
    extra.append(r.get("kind", ""))
    extra.append((r.get("game") or "").upper())
    head += "  ·  ".join([""] + [e for e in extra if e]) if extra else ""

    lines = [head]
    if r.get("description"):
        lines.append(r["description"])

    # 人工条目（社区常识）：直接给完整答案，不再走「解锁条件」那套格式
    answer = r.get("answer")
    if answer:
        lines.append("")
        lines.extend(answer.split("\n"))
        if verbose and r.get("source"):
            lines.append("")
            lines.append("【依据】" + r["source"])
        return "\n".join(lines)

    lines.append("")
    if r.get("flat"):
        lines.append("【解锁条件】")
        flat = r["flat"]
        # flat 可能是 list（已展开的行）或 bool（旧格式标记）
        if isinstance(flat, (list, tuple)):
            lines.extend(flat)
        else:
            lines.append("（条件链见下方出处对应文件）")
    else:
        lines.append("（这条没有记录到具体条件）")

    if verbose and r.get("sources"):
        lines.append("")
        lines.append("【出处】")
        for s in r["sources"][:4]:
            lines.append("  · " + s)
    return "\n".join(lines)


def kind_summary(game=None):
    from collections import Counter
    items = all_recipes(game)
    c = Counter(r.get("kind") for r in items)
    return dict(c.most_common())


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "关羽"
    r = lookup(q)
    if r:
        print(format_recipe(r))
    else:
        print(f"没找到「{q}」")
        print("\n收录统计：", kind_summary())
