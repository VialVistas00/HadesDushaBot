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
    "关羽": "SpearSpinTravel", "冷艳锯": "SpearSpinTravel",
    "亚瑟": "SwordConsecrationTrait", "王者之剑": "SwordConsecrationTrait",
    "路西法": "GunLoadedGrenadeTrait", "罗摩": "BowBondTrait",
    "贝奥武夫": "ShieldLoadAmmoTrait", "吉尔伽美什": "FistDetonateTrait",
    "喀耳刻": "MixerGBoss_1", "摩墨斯": "MixerGBoss_2", "阿努比斯": "MixerGBoss_3",
    "阿尔忒弥斯": "MixerGBoss_4", "美狄亚": "MixerGBoss_5",
}

WEAPON_HINTS = {
    "矛": "永恒之矛", "永恒之矛": "永恒之矛", "枪": "永恒之矛",
    "剑": "冥河之剑", "冥河之剑": "冥河之剑",
    "盾": "埃癸斯之盾", "埃癸斯": "埃癸斯之盾",
    "弓": "月石之弓", "月石之弓": "月石之弓",
    "拳": "马尔丰之拳", "马尔丰": "马尔丰之拳",
    "炮": "伊格尼斯炮", "伊格尼斯": "伊格尼斯炮",
    "杖": "月杖", "法杖": "月杖", "月杖": "月杖",
    "双刃": "姐妹双刃", "匕首": "姐妹双刃",
    "斧": "月光石斧", "银颅": "银颅", "火炬": "黑焰火炬", "外衣": "黑色外衣",
}

ORDINAL = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
           "1": 1, "2": 2, "3": 3, "4": 4, "5": 5}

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

    # 2) 标题完全等于 / 包含
    for r in items:
        t = (r.get("title") or "").lower()
        if t and t == ql:
            return r
    for r in items:
        t = (r.get("title") or "").lower()
        if t and t in ql:
            return r

    # 3) 别名
    for r in items:
        for a in r.get("aliases") or []:
            if a and a.lower() in ql:
                return r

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
    for w, wcn in WEAPON_HINTS.items():
        if w in q:
            weapon = wcn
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
    if weapon and not num:
        cands = [r for r in items if r.get("weapon") == weapon and r.get("flat")]
        if len(cands) == 1:
            return cands[0]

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
    lines.append("")
    if r.get("flat"):
        lines.append("【解锁条件】")
        lines.extend(r["flat"])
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
