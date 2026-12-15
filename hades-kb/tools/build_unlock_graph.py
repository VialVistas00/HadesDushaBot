#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一解锁条件提取器（简化稳健版）。

设计原则：**不做"容器 vs 实体"的启发式判断** —— 那套逻辑反复出错。
改为：遍历表内所有层级的 `Name = { ... }`，凡是自身带 Required* 条件的，
就收录为一条实体。同名去重，容器与叶片各自保留。
后续在配方合成阶段按"是否有子实体"过滤容器即可（在数据层面做，更可控）。

覆盖两作语法：
  H1  扁平：GameStateRequirements = { RequiredTextLines = {...} }
  H2  Path ：UnlockGameStateRequirements = { { Path = {...}, HasAll = {...} } }
"""
import json, os, re, sys
from pathlib import Path

KB = Path(os.environ.get("HADES_KB_DIR", r"D:\数据文件\项目\Hades杜莎bot\hades-kb"))
RAW = Path(os.environ["HADES_RAW"]) if os.environ.get("HADES_RAW") else KB / "raw"
IDX = KB / "index"

KEY_RE = re.compile(r'^(\t*)([A-Za-z_]\w*)\s*=\s*(.*)$')
DECL_RE = re.compile(r'^(\t*)(?:GameData\.|ScreenData\.)?([A-Za-z_]\w*)\s*=\s*(.*)$')


def indent(s):
    n = 0
    for ch in s:
        if ch == '\t':
            n += 1
        else:
            break
    return n


def read_lines(p):
    try:
        return p.read_text(encoding='utf-8-sig', errors='replace').splitlines()
    except Exception:
        return []


def find_block(lines, name, base_indent):
    for i, ln in enumerate(lines):
        m = DECL_RE.match(ln)
        if not m or m.group(1) != '\t' * base_indent or m.group(2) != name:
            continue
        j = i
        while j < len(lines) and '{' not in lines[j]:
            j += 1
            if j - i > 3:
                break
        if j >= len(lines):
            return None
        depth = 0
        k = j
        while k < len(lines):
            depth += lines[k].count('{') - lines[k].count('}')
            if depth <= 0 and k >= j:
                return (j, k)
            k += 1
        return (j, len(lines) - 1)
    return None


def collect_values(line_list):
    buf = "\n".join(line_list)
    vals = []
    for m in re.finditer(r'"([^"]*)"', buf):
        vals.append(m.group(1))
    for m in re.finditer(r'=\s*(-?\d+(?:\.\d+)?)\s*,?\s*$', buf, re.M):
        vals.append(m.group(1))
    return vals


# ---------------------------------------------------------------- Hades I
COND_KINDS_H1 = {
    "RequiredTextLines": "对话", "RequiredAnyTextLines": "对话(任一)",
    "RequiredFalseTextLines": "对话(未看)", "RequiredQueuedTextLines": "对话(排队)",
    "RequiredSeenRooms": "房间", "RequiredRoom": "房间", "RequiredFalseRooms": "房间(未去)",
    "RequiredCosmetics": "设施", "RequiredNumCosmeticsMin": "设施数量",
    "RequiredMinUnlockedWeaponEnchantments": "形态数量",
    "RequiredMinCompletedRuns": "通关次数", "RequiredMinRunsCleared": "通关次数",
    "RequiredTrait": "天赋", "RequiredGodLoot": "赐福",
    "RequiredMinActiveMetaUpgradeLevel": "虚空之镜",
    "RequiredTrueFlags": "剧情标记", "RequiredMinNPCInteractions": "NPC互动",
    "RequiredMinBiomeDepth": "深度", "RequiredEncounters": "遭遇",
    "RequiredKills": "击杀", "RequiredWeapon": "武器",
    "RequiredScreenViewed": "界面", "RequiredLastInteractedWeaponUpgrade": "形态",
    "RequiredMinElapsedTime": "时长", "RequiredLastLinePlayed": "对话",
    "RequiredDifficulty": "难度", "RequiredMetaUpgradeLevel": "升级等级",
    "RequiredMaxHealthFraction": "血量比例", "RequiredMinHealthFraction": "血量下限",
    "RequiredMinLastStands": "复活次数", "RequiredMaxLastStands": "复活次数上限",
    "RequiredAccumulatedMetaPoints": "累计暗物质",
    "RequiredResources": "资源", "RequiredResource": "资源",
    "RequiredBiome": "区域", "RequiredFalseBiome": "区域(未到)",
    "RequiredMinQuestsComplete": "已完成预言数",
    "RequiredMinMaxedWeaponEnchantments": "满级形态数",
    "RequiredOneOfTraits": "任一指定天赋",
    "RequiredUniqueGodTraitsTaken": "不同神明的祝福数",
    "RequiredUniqueWeaponUpgradesTaken": "不同武器改造数",
    "RequiredWeaponsUnlocked": "已解锁武器数",
    "RequiredAnyAssistKeepsake": "任一援助信物",
    "RequiredAnyCaughtFishTypesOfEach": "各区域鱼类",
    "RequiredAnyOtherTextLines": "对话(任一其他)",
    "RequiredTextLinesThisRoom": "本房间对话",
    "RequiredFalseTextLinesThisRun": "本轮未看的对话",
    "RequiredFalseTextLinesLastRun": "上轮未看的对话",
    "RequiredMetaPointsMin": "暗物质下限",
    "RequiredEpilogue": "结局进度",
    "RequiredVoiceLinesPlayed": "已播语音",
    "RequiredPlayerState": "玩家状态",
    "RequiredUnitAlive": "单位存活",
    "RequiredFalseFlags": "剧情标记(未触发)",
    "RequiredFalseTraits": "天赋(未拥有)",
    "RequiredFalseTrait": "天赋(未拥有)",
    "RequiredFalseEncounters": "遭遇(未经历)",
    "RequiredPurchase": "已购买",
}


def kind_of(field):
    if "TextLine" in field or "LinePlayed" in field:
        return "对话"
    if "Room" in field:
        return "房间"
    if "Trait" in field:
        return "天赋"
    if "Cosmetic" in field:
        return "设施"
    if "Resource" in field or "MetaPoint" in field:
        return "资源"
    if "Run" in field or "Clear" in field:
        return "局数"
    if "Weapon" in field:
        return "武器"
    if "Enemy" in field or "Kill" in field:
        return "击杀"
    if "Biome" in field:
        return "区域"
    if "Flag" in field:
        return "剧情标记"
    return "条件"


def parse_conditions_h1(lines, start, end):
    out = []
    i = start
    while i <= end and i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip().startswith('--'):
            i += 1
            continue
        m = KEY_RE.match(ln)
        if not m:
            i += 1
            continue
        key, rest = m.group(2), m.group(3)
        if not key.startswith("Required"):
            i += 1
            continue
        vals = []
        if rest.strip().startswith('{'):
            buf = [rest]
            j = i
            depth = rest.count('{') - rest.count('}')
            while depth > 0 and j + 1 <= end:
                j += 1
                buf.append(lines[j])
                depth += lines[j].count('{') - lines[j].count('}')
            vals = collect_values(buf)
            i = j + 1
        else:
            v = rest.strip().rstrip(',')
            if v.startswith('"') and v.endswith('"'):
                vals = [v[1:-1]]
            elif v in ('true', 'false'):
                vals = [v]
            elif re.match(r'^-?\d', v):
                vals = [v]
            i += 1
        if vals:
            out.append({"kind": COND_KINDS_H1.get(key) or kind_of(key),
                        "field": key, "values": vals})
    return out


def parse_inline_conditions_h1(lines, start, end):
    """单行内联：UnlockGameStateRequirements = { RequiredTextLines = { "X" } }"""
    out = []
    for i in range(start, min(end + 1, len(lines))):
        m = KEY_RE.match(lines[i])
        if not m:
            continue
        key, rest = m.group(2), m.group(3)
        if not (key.endswith("Requirement") or key.endswith("Requirements")):
            continue
        if 'Required' not in rest or '{' not in rest:
            continue
        for mm in re.finditer(r'(Required[A-Za-z_]+)\s*=\s*\{([^}]*)\}', rest):
            f, body = mm.group(1), mm.group(2)
            vals = [x.strip().strip('"') for x in body.split(',') if x.strip()]
            vals = [v for v in vals if v and v != 'true']
            if vals:
                out.append({"kind": COND_KINDS_H1.get(f) or kind_of(f),
                            "field": f, "values": vals})
    return out


# ---------------------------------------------------------------- Hades II
PATH_KIND = {
    ("GameState", "WeaponsUnlocked"): "已解锁武器",
    ("GameState", "TraitsTaken"): "已获得天赋",
    ("GameState", "MetaUpgradeState"): "虚空之镜/卡牌",
    ("GameState", "RunHistory"): "局记录",
    ("GameState", "HighestShrineUpgrade"): "契约等级",
    ("GameState", "SeenRooms"): "去过的房间",
    ("GameState", "Encounters"): "遭遇",
    ("GameState", "Cosmetics"): "设施",
    ("GameState", "Resources"): "资源",
    ("GameState", "GiftHistory"): "赠礼",
    ("GameState", "NPCInteractions"): "NPC互动",
    ("GameState", "TotalRuns"): "总局数",
    ("GameState", "TotalClears"): "通关次数",
    ("GameState", "LastStands"): "复活次数",
}


def parse_conditions_h2(lines, start, end):
    out = []
    i = start
    while i <= end:
        ln = lines[i]
        s = ln.strip()
        if s.startswith('NamedRequirements'):
            vals = collect_values(lines[i:i + 3])
            if vals:
                out.append({"kind": "复用条件组", "field": "NamedRequirements",
                            "values": vals, "path": []})
            i += 1
            continue
        if s == '{' or s.endswith('{') or s.endswith('={'):
            depth = ln.count('{') - ln.count('}')
            j = i
            while depth > 0 and j + 1 <= end:
                j += 1
                depth += lines[j].count('{') - lines[j].count('}')
            body = "\n".join(lines[i:j + 1])
            pm = re.search(r'Path(?:True|False)?\s*=\s*\{([^}]*)\}', body)
            if pm:
                parts = [x.strip().strip('"') for x in pm.group(1).split(',') if x.strip()]
                op = None
                for o in ("HasAll", "HasAny", "HasNone", "IsAny", "IsNone", "IsAll",
                          "PathTrue", "PathFalse", "EqualTo", "LessThan", "GreaterThan"):
                    if re.search(rf'\b{o}\b', body):
                        op = o
                        break
                vals = []
                for o in ("HasAll", "HasAny", "IsAny", "IsAll"):
                    mm = re.search(rf'{o}\s*=\s*\{{([^}}]*)\}}', body)
                    if mm:
                        vals.extend(x.strip().strip('"') for x in mm.group(1).split(',') if x.strip())
                if not vals:
                    mm = re.search(r'(?:EqualTo|GreaterThan|LessThan)\s*=\s*(-?\d+(?:\.\d+)?)', body)
                    if mm:
                        vals = [mm.group(1)]
                kind = "条件"
                for pre, kk in PATH_KIND.items():
                    if len(parts) >= len(pre) and tuple(parts[:len(pre)]) == pre:
                        kind = kk
                        break
                if kind == "条件" and parts:
                    kind = parts[0]
                out.append({"kind": kind, "field": op or "Path",
                            "path": parts, "values": vals})
            i = j + 1
            continue
        i += 1
    return out


# ---------------------------------------------------------------- 实体抽取
TABLE_FILE_ALIAS = {
    "WeaponShopItemData": ["WeaponShopData.lua"],
    "GiftData": ["KeepsakeData.lua", "GiftData.lua"],
    "MetaUpgradeCardData": ["MetaUpgradeData.lua"],
    "MusicTrackData": ["MusicData.lua"],
}

SKIP_NAMES = {
    "InheritFrom", "Costs", "CostTable", "PropertyChanges", "Components",
    "Settings", "Config", "Icon", "Image", "Sound", "Cue", "Portrait",
    "MaxUpgradeLevel", "DisplayName", "Description", "Name", "Text",
    # H2 常见非实体键
    "Path", "PathTrue", "PathFalse", "HasAll", "HasAny", "HasNone",
    "IsAny", "IsNone", "IsAll", "EqualTo", "GreaterThan", "LessThan",
    "NamedRequirements", "GameStateRequirements", "UnlockGameStateRequirements",
    "OnActivateFunctionName", "PreLineWait", "PlayOnce", "BreakIfPlayed",
    "RandomRemaining", "UsePlayerSource", "CopyGameStateRequirements",
    "ShowIfRequirements", "HideIfRequirements", "SkipAnim", "NoTarget",
    "Cooldowns", "PreTriggerAnimation", "SuccessiveChanceToPlay",
    "DisplayInEditor", "DebugOnly", "InheritFrom", "Requirements",
    # 常见的参数/属性键
    "Value", "Values", "Amount", "Duration", "Radius", "Damage",
    "EffectName", "Property", "PropertyName", "LuaProperty",
    "OnEquippedFunctionName", "OnUnequippedFunctionName",
    "Watermark", "GamepadNavigation", "OpenSound", "CloseSound",
    # 条件表达式用的运算符（H2 Comparison 类）
    "Comparison", "Operator", "Left", "Right", "Clamp",
}

# 明显不像"可解锁实体"的键名前缀
BAD_PREFIX = ("On", "Pre", "Post", "Get", "Set", "Is", "Has", "Check", "Update",
              "Should", "Can", "Do", "Play", "Show", "Hide", "Copy", "Watermark")


def _is_condition_key(name):
    if name.startswith("Required"):
        return True
    if name in SKIP_NAMES:
        return True
    if name.endswith("Requirements") or name.endswith("Requirement"):
        return True
    # 回调/动作类：OnActivateFunctionName / PreLineWait / GetXxx
    for pre in BAD_PREFIX:
        if name.startswith(pre) and len(name) > len(pre):
            nxt = name[len(pre)]
            if nxt.isupper():
                return True
    return False


def script_dir(game):
    for c in (RAW / game / "Scripts", RAW / game):
        if c.exists() and any(c.glob("*.lua")):
            return c
    return None


def extract_table_file(path, table_name, game, entity_kind):
    lines = read_lines(path)
    if not lines:
        return []
    blk = None
    for base in (0, 1, 2):
        blk = find_block(lines, table_name, base)
        if blk:
            break
    if not blk:
        return []
    b0, b1 = blk

    out = []
    seen = set()

    def scan(rs, re_, depth=0, ctx=None):
        """ctx: 最近一层"武器组"名字（SwordWeapon / SpearWeapon …）。"""
        if depth > 5:
            return
        i = rs
        while i <= re_ and i < len(lines):
            # 情况 A：匿名数组元素 `{` —— 武器形态数组里每个形态都是这种写法
            stripped = lines[i].strip()
            if stripped == '{' and re.match(r'^(Sword|Spear|Shield|Bow|Fist|Gun)Weapon$',
                                            ctx or ""):
                d0 = 0
                kk = i
                while kk <= re_ and kk < len(lines):
                    d0 += lines[kk].count('{') - lines[kk].count('}')
                    if d0 <= 0 and kk > i:
                        break
                    kk += 1
                trait = None
                for y in range(i, min(kk + 1, i + 40)):
                    mt = re.search(r'TraitName\s*=\s*"([^"]+)"', lines[y])
                    if mt:
                        trait = mt.group(1)
                        break
                if trait:
                    conds = parse_conditions_h1(lines, i, kk)
                    if not conds:
                        conds = parse_inline_conditions_h1(lines, i, kk)
                    if conds and (trait, i) not in seen:
                        seen.add((trait, i))
                        out.append({
                            "id": trait,
                            "container": ctx,
                            "weapon_group": ctx,
                            "kind": entity_kind,
                            "source": f"Scripts/{path.name}: 第 {i+1}-{kk+1} 行",
                            "requires": conds,
                            "depth": indent(lines[i]),
                        })
                    scan(i + 1, kk, depth + 1, ctx)
                    i = kk + 1
                    continue

            m = KEY_RE.match(lines[i])
            if not m:
                i += 1
                continue
            name = m.group(2)
            # 进入新的武器组时记住它
            cur_ctx = ctx
            if re.match(r'^(Sword|Spear|Shield|Bow|Fist|Gun)Weapon$', name):
                cur_ctx = name
            if _is_condition_key(name):
                i += 1
                continue
            j = i
            while j <= re_ and '{' not in lines[j]:
                j += 1
                if j - i > 3:
                    break
            if j > re_ or j >= len(lines):
                i += 1
                continue
            d = 0
            k = j
            while k <= re_ and k < len(lines):
                d += lines[k].count('{') - lines[k].count('}')
                if d <= 0 and k >= j:
                    break
                k += 1
            if k > re_:
                k = re_

            if game == "hades1":
                conds = parse_conditions_h1(lines, i, k)
                if not conds:
                    conds = parse_inline_conditions_h1(lines, i, k)
            else:
                conds = parse_conditions_h2(lines, i, k)

            # 名字：武器形态优先用 TraitName
            eid = name
            if entity_kind in ("武器形态", "武器/形态商店"):
                for y in range(i, min(k + 1, i + 30)):
                    mt = re.search(r'TraitName\s*=\s*"([^"]+)"', lines[y])
                    if mt:
                        eid = mt.group(1)
                        break

            if conds:
                key = (eid, i)
                if key not in seen:
                    seen.add(key)
                    out.append({
                        "id": eid,
                        "container": name if eid != name else None,
                        "weapon_group": cur_ctx,
                        "kind": entity_kind,
                        "source": f"Scripts/{path.name}: 第 {i+1}-{k+1} 行",
                        "requires": conds,
                        "depth": indent(lines[i]),
                    })
            scan(j, k, depth + 1, cur_ctx)
            i = k + 1

    scan(b0, b1)
    return out


TARGETS_H1 = [
    ("WeaponUpgradeData", "武器形态"),
    ("ConditionalItemData", "商店/条件道具"),
    ("MetaUpgradeData", "虚空之镜升级"),
    ("AchievementData", "成就"),
    ("GiftData", "赠礼/信物"),
    ("LootData", "掉落与恩赐"),
    ("EncounterData", "遭遇"),
    ("ConsumableData", "消耗品"),
    ("ObjectiveData", "预言"),
    ("EnemyUpgradeData", "敌人强化"),
    ("MusicTrackData", "音乐"),
    ("ResourceData", "资源"),
    ("GhostData", "冥府幽灵"),
    ("ShrineClearData", "契约奖励"),
    ("RunClearMessageData", "通关提示"),
    ("AssistUpgradeData", "援助"),
]

TARGETS_H2 = [
    ("WeaponShopItemData", "武器/形态商店"),
    ("BountyData", "赏金"),
    ("QuestData", "任务"),
    ("FamiliarData", "使魔"),
    ("FamiliarShopItemData", "使魔商店"),
    ("CostumeData", "服装"),
    ("GardenData", "花园"),
    ("AchievementData", "成就"),
    ("HarvestData", "采集"),
    ("ConsumableData", "消耗品"),
    ("BadgeData", "徽章"),
    ("CodexData", "图鉴"),
    ("ResourceData", "资源"),
    ("StoreData", "商店"),
    ("SurfaceShopData", "地面商店"),
    ("WorldUpgradeData", "世界升级"),
    ("SpellTalentData", "法术天赋"),
    ("ObjectiveData", "目标"),
    ("GiftData", "赠礼/信物"),
    ("MusicTrackData", "音乐"),
    ("RunClearMessageData", "通关提示"),
    ("NamedRequirementsData", "条件组"),
    ("GhostData", "幽灵"),
    ("EncounterData", "遭遇"),
]


def extract_dialogs(scriptdir, game):
    """对话条目的触发条件索引（H1 专有）：NPCData 里 NPC_XXX 下的对话条目。
    这是"解锁链第二层"的来源——武器形态只说"要某对话"，对话自己又有一堆前置。"""
    p = scriptdir / "NPCData.lua"
    lines = read_lines(p)
    if not lines:
        return {}
    out = {}
    cur_npc = None
    for i, ln in enumerate(lines):
        m = KEY_RE.match(ln)
        if not m:
            continue
        ind = indent(ln)
        name = m.group(2)
        if ind == 1 and name.startswith("NPC_"):
            cur_npc = name
            continue
        if ind == 3 and m.group(3).strip() == '' and cur_npc:
            if i + 1 < len(lines) and lines[i + 1].strip() == '{':
                end = i + 1
                depth = 0
                while end < len(lines):
                    depth += lines[end].count('{') - lines[end].count('}')
                    if depth <= 0 and end > i + 1:
                        break
                    end += 1
                conds = parse_conditions_h1(lines, i + 2, end)
                if not conds:
                    conds = parse_inline_conditions_h1(lines, i + 2, end)
                if conds:
                    out[name] = {"npc": cur_npc, "requires": conds,
                                 "source": f"Scripts/NPCData.lua: 第 {i+1} 行"}
    return out


def main():
    res = {}
    for game, targets in (("hades1", TARGETS_H1), ("hades2", TARGETS_H2)):
        d = script_dir(game)
        if not d:
            print(f"  [skip] {game}")
            continue
        ent = {}
        total = 0
        for table, kind in targets:
            cands = [d / f"{table}.lua"] + [d / a for a in TABLE_FILE_ALIAS.get(table, [])]
            p = next((c for c in cands if c.exists()), None)
            if p is None:
                continue
            items = extract_table_file(p, table, game, kind)
            if items:
                ent.setdefault(kind, []).extend(items)
                total += len(items)
                print(f"  {game} {kind:14s} ({table}): {len(items):5d} 条")
        dialogs = extract_dialogs(d, game) if game == "hades1" else {}
        if dialogs:
            print(f"  {game} 对话条件索引: {len(dialogs)} 条")
        res[game] = {"entities": ent, "total": total, "dialogs": dialogs}
        print(f"  {game} 合计 {total} 条\n")

    IDX.mkdir(parents=True, exist_ok=True)
    p = IDX / "unlock_graph.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[OK] {p}  {p.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
