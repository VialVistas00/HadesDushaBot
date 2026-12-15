#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配方合成器 v4 —— 数据清洗 + 全类型覆盖。

从 unlock_graph.json（3648 条原始抽取）清洗出真正"可解锁"的实体：
  1. 丢掉配音/回调/内部函数类名字（OnSpawnVoiceLines / PlayOnce / HasTraitNameInRoom…）
  2. 丢掉容器残留（同名多条时，保留条件最丰富的那条）
  3. 丢掉纯"对话变体"条目（如 ZeusWithAphrodite01 是对话，不是可解锁物）

保留的类别分三档：
  A 级（玩家真会问）：武器形态、商店道具、虚空之镜、奥秘卡、使魔、服装、赏金、成就、赠礼
  B 级（偶尔问）：预言、遭遇、消耗品、世界升级、图鉴、资源、音乐
  C 级（内部，不上浮）：其余

产物 recipe_lib.json —— 服务器只读，零递归计算。
"""
import json, os, re, sqlite3, sys
from pathlib import Path

KB = Path(os.environ.get("HADES_KB_DIR", r"D:\数据文件\项目\Hades杜莎bot\hades-kb"))
IDX = KB / "index"
GRAPH = IDX / "unlock_graph.json"
DB = IDX / "kb.sqlite"
OUT = IDX / "recipe_lib.json"

# ---- 名字黑名单：配音/回调/内部结构 ----
BAD_NAME_RE = re.compile(
    r'(VoiceLines?|Sound|Cue|Anim|Presentation|Function|Callback|Thread|'
    r'PlayOnce|Played|HasTrait|DoesNot|Should|Check|Set|Get|Update|'
    r'Components?|Settings?|Defaults?|Template|Base$|^On[A-Z]|^Is[A-Z]|'
    r'FileName|Icon|Portrait|Texture|Text$|Color|Format|Params?)$'
)

# ---- 类别优先级 ----
TIER = {
    "武器形态": "A", "武器/形态商店": "A", "商店/条件道具": "A",
    "虚空之镜升级": "A", "奥秘卡": "A", "使魔": "A", "使魔商店": "A",
    "服装": "A", "赏金": "A", "成就": "A", "赠礼/信物": "A",
    "花园": "B", "预言": "B", "遭遇": "B", "消耗品": "B",
    "世界升级": "B", "图鉴": "B", "资源": "B", "音乐": "B",
    "任务": "B", "目标": "B", "采集": "B", "商店": "B", "地面商店": "B",
}

# ---- 人类可读映射 ----
FLAG_NAMES = {"AspectsUnlocked": "武器形态系统已开放（首次通关后解锁）",
              "InFlashback": "处于回忆场景"}
ROOM_NAMES = {
    "D_Boss01": "冥府大厅（击败哈迪斯并回到大厅后计入）", "D_Hub": "冥府大厅",
    "B_Boss01": "塔耳塔洛斯·复仇女神战", "C_Boss01": "阿斯福德·海德拉战",
    "F_Boss01": "极乐世界·忒修斯与弥诺陶洛斯战", "G_Boss01": "斯堤克斯·冥河摆渡战",
}
COSMETIC_NAMES = {
    "QuestLog": "委托日志（承包商 · Fated List of Minor Prophecies）",
    "FishingRod": "钓鱼竿（承包商）",
}
SCREEN_NAMES = {
    "WeaponUpgradeScreen": "武器形态界面（冥府大厅的武器架）",
    "WeaponShopScreen": "武器商店", "MirrorScreen": "虚空之镜",
    "StoreScreen": "商店界面", "ArcanaScreen": "奥秘卡界面",
}
WEAPON_CN = {
    "SwordWeapon": "冥河之剑", "SpearWeapon": "永恒之矛", "ShieldWeapon": "埃癸斯之盾",
    "BowWeapon": "月石之弓", "FistWeapon": "马尔丰之拳", "GunWeapon": "伊格尼斯炮",
    "WeaponStaffSwing": "月杖", "WeaponDagger": "姐妹双刃", "WeaponAxe": "月光石斧",
    "WeaponLob": "银颅", "WeaponTorch": "黑焰火炬", "WeaponSuit": "黑色外衣",
}
RESOURCE_CN = {
    "MetaPoints": "暗物质", "SuperGiftPoints": "仙酒", "GiftPoints": "蜜露",
    "LockKeys": "钥匙", "Gems": "宝石", "Diamonds": "钻石", "Ambrosia": "仙酒",
    "Nectar": "蜜露", "Bones": "骨头", "Psyche": "灵魂", "Money": "冥币",
    "CardPoints": "尘灰", "Ash": "灰烬", "Bronze": "青铜",
}

FIELD_GUIDE = {
    "RequiredTextLines": "必须听过这些对话",
    "RequiredAnyTextLines": "下列对话听过任意一条即可",
    "RequiredQueuedTextLines": "相关对话已进入队列",
    "RequiredFalseTextLines": "以下对话必须【还没看过】，否则不会出现",
    "RequiredSeenRooms": "必须已经去过",
    "RequiredRoom": "必须在指定房间内",
    "RequiredCosmetics": "必须已在承包商处购买",
    "RequiredNumCosmeticsMin": "承包商设施数量达到要求",
    "RequiredMinUnlockedWeaponEnchantments": "已解锁的武器形态总数达到要求",
    "RequiredMinCompletedRuns": "至少通关",
    "RequiredMinRunsCleared": "至少通关",
    "RequiredTrait": "需要已获得天赋",
    "RequiredGodLoot": "需要已获得对应神明的赐福",
    "RequiredMinActiveMetaUpgradeLevel": "虚空之镜对应升级等级达到要求",
    "RequiredTrueFlags": "需要满足剧情标记",
    "RequiredMinNPCInteractions": "与该 NPC 互动次数达到要求",
    "RequiredMinBiomeDepth": "推进深度达到要求",
    "RequiredEncounters": "需要经历指定遭遇",
    "RequiredKills": "击杀数量达到要求",
    "RequiredWeapon": "需要装备",
    "RequiredScreenViewed": "必须打开过",
    "RequiredLastInteractedWeaponUpgrade": "最近查看过指定形态",
    "RequiredMinElapsedTime": "游戏内经过时间达到要求",
    "RequiredLastLinePlayed": "需要刚说完某句话",
    "RequiredAccumulatedMetaPoints": "累计暗物质达到",
    "RequiredResources": "需要持有资源",
    "RequiredResource": "需要消耗资源",
    "RequiredBiome": "需要在指定区域",
    "RequiredMinHealthFraction": "血量高于",
    "RequiredMaxHealthFraction": "血量低于",
    "RequiredMinLastStands": "复活次数至少",
    "RequiredMaxLastStands": "复活次数最多",
    "RequiredMinQuestsComplete": "已完成的预言数量达到",
    "RequiredMinMaxedWeaponEnchantments": "满级武器形态数量达到",
    "RequiredOneOfTraits": "需要拥有其中任一",
    "RequiredUniqueGodTraitsTaken": "不同神明的祝福种类达到",
    "RequiredUniqueWeaponUpgradesTaken": "不同武器改造种类达到",
    "RequiredWeaponsUnlocked": "已解锁武器数量达到",
    "RequiredAnyAssistKeepsake": "需要任一援助型信物",
    "RequiredAnyCaughtFishTypesOfEach": "各区域鱼类收集达到",
    "RequiredAnyOtherTextLines": "下列对话听过任意一条即可",
    "RequiredTextLinesThisRoom": "需要在本房间听过",
    "RequiredFalseTextLinesThisRun": "本轮必须【还没看过】",
    "RequiredFalseTextLinesLastRun": "上轮必须【还没看过】",
    "RequiredFalseFlags": "剧情标记必须【未触发】",
    "RequiredFalseTraits": "天赋必须【未拥有】",
    "RequiredFalseTrait": "天赋必须【未拥有】",
    "RequiredFalseEncounters": "遭遇必须【未经历】",
    "RequiredInvestmentTraitName": "需要投资升级",
}

CJK = re.compile(r'[\u4e00-\u9fff]')


def clean(s):
    if not s:
        return ""
    s = re.sub(r'\{[^}]*\}', '', s)
    s = re.sub(r'\$[\w\.]+', '', s)
    s = s.replace('\\n', ' ').replace('\n', ' ')
    return re.sub(r'\s{2,}', ' ', s).strip()


class Gen:
    def __init__(self):
        self.graph = json.loads(GRAPH.read_text(encoding="utf-8"))
        self.con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        self.con.row_factory = sqlite3.Row
        self._t = {}

    def text_of(self, eid):
        if eid in self._t:
            return self._t[eid]
        rows = self.con.execute("SELECT lang, text FROM entry WHERE eid = ?", (eid,)).fetchall()
        by = {r["lang"]: r["text"] for r in rows}
        v = by.get("zh-CN") or by.get("en") or (next(iter(by.values())) if by else None)
        self._t[eid] = v
        return v

    def title_of(self, eid):
        t = self.text_of(eid)
        if not t:
            return None
        m = re.search(r'DisplayName:\s*([^|]+)', t)
        return clean(m.group(1)) if m else None

    def desc_of(self, eid):
        """取描述文本。游戏描述里大量 {$Keywords.Attack} 这类占位符被清空后
        会留下 "持有，但你的 和 会降低" 这种断句，所以只有"干净"时才返回。"""
        t = self.text_of(eid)
        if not t:
            return ""
        m = re.search(r'Description:\s*(.+?)(?:\||$)', t, re.S)
        if not m:
            return ""
        raw = m.group(1)
        # 占位符越多，清空后越破碎
        holes = len(re.findall(r'\{\$[^}]+\}|\$\w+', raw))
        if holes > 1:
            return ""
        out = clean(raw)[:200]
        # 清空后出现连续空格或句首缺主语，也不给
        if re.search(r'^[，。、]|\s{2,}|^的|时，你的也会', out):
            return ""
        return out

    def label(self, eid):
        for suf in ("", "Upgrade", "_Name", "Aspect"):
            t = self.title_of(eid + suf)
            if t and not re.search(r'^(Display|Description)', t):
                return t
        if eid in WEAPON_CN:
            return WEAPON_CN[eid]
        if eid in RESOURCE_CN:
            return RESOURCE_CN[eid]
        if eid in ROOM_NAMES:
            return ROOM_NAMES[eid]
        return eid

    def render_cond(self, c):
        f, kind, vals = c.get("field"), c.get("kind"), c.get("values") or []
        path = c.get("path") or []

        if f in FIELD_GUIDE and not path:
            guide = FIELD_GUIDE[f]
            if f in ("RequiredTextLines", "RequiredAnyTextLines", "RequiredAnyOtherTextLines"):
                return guide, [f"「{self.label(v)}」" for v in vals]
            if f in ("RequiredFalseTextLines", "RequiredFalseTextLinesThisRun",
                     "RequiredFalseTextLinesLastRun"):
                return guide, [self.label(v) for v in vals]
            if f in ("RequiredSeenRooms", "RequiredRoom"):
                return guide, [ROOM_NAMES.get(v, self.label(v)) for v in vals]
            if f == "RequiredCosmetics":
                return guide, [COSMETIC_NAMES.get(v, self.label(v)) for v in vals]
            if f == "RequiredScreenViewed":
                return guide, [SCREEN_NAMES.get(v, v) for v in vals]
            if f == "RequiredMinUnlockedWeaponEnchantments":
                return f"已解锁的武器形态（Aspect）总数 ≥ {vals[0]} 个（任何武器都算）", []
            if f in ("RequiredMinCompletedRuns", "RequiredMinRunsCleared"):
                return f"至少通关 {vals[0]} 次", []
            if f == "RequiredAccumulatedMetaPoints":
                return f"累计暗物质达到 {vals[0]}", []
            if f == "RequiredMinNPCInteractions":
                return f"与该 NPC 互动次数 ≥ {vals[0]}", []
            if f == "RequiredMinElapsedTime":
                return f"该条件的游戏内冷却/间隔达到 {vals[0]}", []
            if f == "RequiredWeapon":
                return f"需要装备 {WEAPON_CN.get(vals[0], vals[0])}", []
            if f in ("RequiredTrait", "RequiredOneOfTraits"):
                return guide, [self.label(v) for v in vals]
            if f == "RequiredWeaponsUnlocked":
                return "需要已解锁武器", [WEAPON_CN.get(v, v) for v in vals]
            if f in ("RequiredFalseFlags",):
                return guide, [FLAG_NAMES.get(v, v) for v in vals]
            if f in ("RequiredTrueFlags",):
                return guide, [FLAG_NAMES.get(v, v) for v in vals]
            if f in ("RequiredMinBiomeDepth", "RequiredMinQuestsComplete",
                     "RequiredMinMaxedWeaponEnchantments", "RequiredUniqueGodTraitsTaken",
                     "RequiredUniqueWeaponUpgradesTaken", "RequiredKills"):
                return f"{guide} {vals[0]}", []
            if f in ("RequiredMinHealthFraction", "RequiredMaxHealthFraction",
                     "RequiredMinLastStands", "RequiredMaxLastStands"):
                return f"{guide} {vals[0]}", []
            if f == "RequiredInvestmentTraitName":
                return f"需要在武器形态界面先投入升级「{self.label(vals[0])}」", []
            return guide, [self.label(v) if not str(v).replace('.', '').isdigit() else str(v)
                           for v in vals]

        if path:
            obj = self._path_object(path)
            op = c.get("field") or ""
            if op in ("HasAll", "HasAny", "IsAny", "IsAll"):
                items = [self.label(v) for v in vals]
                if items:
                    return f"需要{obj}", [f"满足其中任意：{' / '.join(items)}" if op in ("HasAny", "IsAny")
                                          else f"{' / '.join(items)}"]
                return f"需要{obj}（已达成任意一项即可）", []
            if op in ("HasNone", "IsNone"):
                return f"需要{obj}", [f"不能是：{', '.join(self.label(v) for v in vals)}"]
            if op == "PathTrue":
                return f"需要{obj}（已解锁/已达成）", []
            if op == "PathFalse":
                return f"需要{obj}【尚未】达成", []
            if op == "EqualTo":
                return f"需要{obj} = {', '.join(vals) if vals else '指定值'}", []
            if op:
                return f"需要{obj}", [f"{op}: {', '.join(vals)}"] if vals else []
            return f"需要{obj}", []

        return f"{f}: {', '.join(str(v) for v in vals)}", []

    def _path_object(self, path):
        """把 Path 数组翻成人话。
        ["GameState","WeaponsUnlocked"]        → 已解锁武器
        ["GameState","MetaUpgradeState","X"]   → 虚空之镜「X」
        ["CurrentRun","CurrentRoom","Name"]    → 当前房间
        ["GameState","TraitsTaken"]            → 已获得的天赋
        """
        if not path:
            return "条件"
        p = [str(x) for x in path]

        # CurrentRun.* —— 局内状态
        if p[0] == "CurrentRun":
            if "CurrentRoom" in p:
                if "Encounter" in p:
                    return "当前房间的遭遇"
                return "当前房间"
            if "Hero" in p:
                return "当前角色状态"
            return "本局状态（" + ".".join(p[1:3]) + "）"

        if p[0] == "GameState":
            if len(p) == 2:
                return {
                    "TotalRuns": "总局数", "TotalClears": "通关次数",
                    "TotalMetaPoints": "累计暗物质", "WeaponsUnlocked": "已解锁的武器",
                    "TraitsTaken": "已获得的天赋", "SeenRooms": "去过的房间",
                    "Resources": "持有的资源", "Cosmetics": "已购买的设施",
                    "GiftHistory": "赠礼记录", "TraitsTakenThisRun": "本局获得的天赋",
                    "WeaponKills": "武器击杀数",
                    "HighestShrineUpgrade": "契约（誓约）等级",
                }.get(p[1], p[1])
            seg = p[1]
            nm = self.label(p[2]) if len(p) > 2 else ""
            table = {
                "MetaUpgradeState": "虚空之镜/奥秘卡",
                "WeaponsUnlocked": "已解锁武器",
                "TraitsTaken": "已获得天赋",
                "RunHistory": "战绩记录",
                "SeenRooms": "去过的房间",
                "Resources": "持有的资源",
                "Cosmetics": "已购买的设施",
                "GiftHistory": "赠礼记录",
                "HighestShrineUpgrade": "契约（誓约）等级",
                "WorldUpgrades": "世界升级",
                "WeaponKills": "武器击杀数",
                "Encounters": "遭遇记录",
                "TextLinesRecord": "对话记录",
                "NPCInteractions": "与 NPC 的互动记录",
                "LastStands": "复活次数",
            }.get(seg, seg)
            return f"{table}「{nm}」" if nm else table

        return ".".join(p[:3])

    def render_list(self, conds, depth=0, seen=None, max_depth=2):
        seen = seen if seen is not None else set()
        out = []
        for c in conds:
            key = (c.get("field"), tuple(map(str, c.get("values") or [])))
            if key in seen:
                continue
            seen.add(key)
            head, items = self.render_cond(c)
            step = {"text": head, "sub": [{"line": it, "sub": []} for it in items]}
            if c.get("field") in ("RequiredTextLines", "RequiredAnyTextLines") and depth < max_depth:
                for v in (c.get("values") or []):
                    info = self.graph.get("hades1", {}).get("dialogs", {}).get(v)
                    if info and info.get("requires"):
                        step["sub"].append({
                            "line": f"「{self.label(v)}」本身的前置条件",
                            "sub_label": "触发这句还需要",
                            "sub": self.render_list(info["requires"], depth + 1, seen, max_depth),
                        })
                        break
            out.append(step)
        return out

    def flatten(self, steps, depth=0):
        out = []
        pad = "  " * depth
        for s in steps:
            out.append(f"{pad}▸ {s['text']}")
            if s.get("sub_label"):
                out.append(f"{pad}   （{s['sub_label']}）")
            for item in s.get("sub", []):
                out.append(f"{pad}   · {item['line']}")
                if item.get("sub"):
                    out.extend(self.flatten(item["sub"], depth + 2))
        return out


def is_bad_name(eid):
    if not eid or len(eid) < 3:
        return True
    if BAD_NAME_RE.search(eid):
        return True
    # 纯小写短标识（如 playonce / settings）
    if eid[0].islower():
        return True
    return False


def main():
    g = Gen()
    lib = {}
    report = {}

    for game in ("hades1", "hades2"):
        ents = g.graph.get(game, {}).get("entities", {})
        gd = {}
        dropped = {"bad_name": 0, "no_title": 0, "dup": 0}

        for kind, items in ents.items():
            tier = TIER.get(kind)
            if tier is None:
                continue
            # 同名去重：优先保留"最具体"的那条
            # 判据：深度更大（叶子）优先；同深度时条件更多优先。
            # 容器条目（深度小）会把整段子树的对话都算成自己的条件，是假信息。
            best = {}
            for e in items:
                eid = e["id"]
                if is_bad_name(eid):
                    dropped["bad_name"] += 1
                    continue
                cur = best.get(eid)
                if cur is None:
                    best[eid] = e
                    continue
                d_new = e.get("depth", 0)
                d_old = cur.get("depth", 0)
                if d_new > d_old:
                    best[eid] = e
                elif d_new == d_old and len(e["requires"]) > len(cur["requires"]):
                    best[eid] = e

            for eid, e in best.items():
                title = g.title_of(eid) or g.title_of(eid + "Upgrade") or e.get("title") or eid
                title = clean(title)
                # 质量闸门：
                #  - 没中文名且 ID 长这样的（纯英文）只在 A 档保留
                #  - 标题等于 ID 说明文本库没有，B 档丢弃
                if not CJK.search(title) and title == eid and tier == "B":
                    dropped["no_title"] += 1
                    continue
                # 名字看起来像内部键（全小写、含 Function/Name 结尾）一律丢
                if re.search(r'(FunctionName|_Id$|^[a-z])', title) and tier != "A":
                    dropped["no_title"] += 1
                    continue

                # 武器组 → 中文武器名
                wgroup = e.get("weapon_group")
                weapon_cn = WEAPON_CN.get(wgroup) if wgroup else None

                desc = g.desc_of(eid + "Aspect") or g.desc_of(eid)
                steps = g.render_list(e["requires"])
                flat = g.flatten(steps)
                if not flat:
                    continue

                srcs = [e.get("source", "")]
                for c in e["requires"]:
                    if c.get("field") in ("RequiredTextLines", "RequiredAnyTextLines"):
                        for v in c.get("values") or []:
                            info = g.graph.get("hades1", {}).get("dialogs", {}).get(v)
                            if info:
                                srcs.append(info["source"] + f"（{v}）")
                        break

                gd[eid] = {
                    "title": title, "kind": kind, "tier": tier, "game": game,
                    "weapon": weapon_cn,
                    "weapon_group": wgroup,
                    "description": desc, "steps": steps, "flat": flat,
                    "sources": [s for s in dict.fromkeys(srcs) if s],
                    "aliases": [a for a in dict.fromkeys(
                        [eid, title, title + "怎么解锁" if title != eid else "",
                         title.replace("形态", "") if "形态" in title else ""]) if a],
                }
        lib[game] = gd
        report[game] = {"kept": len(gd), "dropped": dropped,
                        "by_kind": {}}
        from collections import Counter
        report[game]["by_kind"] = dict(Counter(v["kind"] for v in gd.values()))
        print(f"  {game}: 保留 {len(gd)} 条（丢弃 {dropped}）")

    OUT.write_text(json.dumps(lib, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[OK] {OUT}  {OUT.stat().st_size/1024:.0f} KB")
    print(f"[OK] 合计 {sum(len(v) for v in lib.values())} 条")
    print(json.dumps(report, ensure_ascii=False, indent=1)[:800])


if __name__ == "__main__":
    main()
