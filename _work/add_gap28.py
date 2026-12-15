# -*- coding: utf-8 -*-
"""补两条：炉火全部双神配对、第一滴血数值。并核查 bot 回答的两处错误。"""
import sys, io, os, json, re, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

# 建中文名索引
INFO = {}
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"', t):
        tid = m.group(1)
        if tid in INFO:
            continue
        seg = t[m.start(): m.start() + 700]
        dn = re.search(r'DisplayName\s*=\s*"([^"]*)"', seg)
        if dn:
            INFO[tid] = (dn.group(1), f, t[:m.start()].count("\n") + 1)

HESTIA_DUOS = [
    ("EchoBurnBoon", 441, "宙斯 Zeus"),
    ("ManaRestoreDamageBoon", 450, "赫拉 Hera"),
    ("SteamBoon", 459, "波塞冬 Poseidon"),
    ("BurnConsumeBoon", 468, "德墨忒尔 Demeter"),
    ("CoverRegenerationBoon", 477, "阿波罗 Apollo"),
    ("BurnRefreshBoon", 486, "阿弗洛狄忒 Aphrodite"),
    ("DoubleMassiveAttackBoon", 540, "赫菲斯托斯 Hephaestus"),
]
print("=" * 80)
print("炉火（Hestia）全部双神配对")
print("=" * 80)
rows = []
for tid, ln, god in HESTIA_DUOS:
    nm = INFO.get(tid, ("（无中文名）", "", 0))[0]
    rows.append((tid, ln, god, nm))
    print("  %-28s line %-4d 配 %-22s = %s" % (tid, ln, god, nm))

lines_txt = "\n".join(
    "· **%s**（%s）—— `%s`，TraitData.lua:%d" % (nm or "（无中文名）", god, tid, ln)
    for tid, ln, god, nm in rows
)

E1 = {
    "id": "h2_hestia_duos",
    "title": "炉火（赫斯提亚 Hestia）的全部双重祝福配对（7 条，含赫拉）",
    "kind": "系统机制",
    "game": "hades2",
    "aliases": ["炉火双神", "赫斯提亚双重祝福", "炉火和赫拉", "炉火配赫拉",
                "炉火全部双神", "Hestia 双重祝福", "赫斯提亚配对", "炉火配谁",
                "炽烈光环", "炉火赫拉双重祝福"],
    "answer": """【炉火（赫斯提亚 Hestia）的全部双重祝福 —— 共 7 条】

| 双神祝福 | 配的神 | 代码条目 | 行号 |
|---|---|---|---|
""" + "\n".join(
        "| **%s** | %s | `%s` | TraitData.lua:%d |" % (nm or "—", god, tid, ln)
        for tid, ln, god, nm in rows) + """

【重点：炉火 × 赫拉 = 「炽烈光环」`ManaRestoreDamageBoon`】
```lua
-- TraitData.lua:448-455
ManaRestoreDamageBoon =
{
    OneFromEachSet =
    {
        LinkedTraitData.HeraLinkTraits,      -- HeraWeaponBoon / SpecialBoon / CastBoon / SprintBoon
        LinkedTraitData.HestiaCoreTraits,    -- HestiaWeaponBoon / SpecialBoon / CastBoon / SprintBoon / ManaBoon
    },
},
```
效果（TraitText.zh-CN.sjson:3695）：
每当你在遭遇中恢复法力时，对所有受「链接」影响的敌人造成伤害。

**这一对是存在的** —— 曾经答过「炉火和赫拉没有这一对」，那是错的。

【为什么容易漏】
`OneFromEachSet` 里可以写两种形式：
· 直接列 boon 名：`{ "HestiaWeaponBoon", "HestiaSpecialBoon", ... }`
· 引用组名：`LinkedTraitData.HestiaCoreTraits`
只 grep 神名（`Hestia`）会漏掉第二种写法 —— 组名里没有「Hestia」这四个字之外的信息，
得回头看 `LinkedTraitData`（TraitData.lua:102-119）才知道它属于谁。

【顺带更正】
曾经答过「炉火能配宙斯、阿弗洛狄忒、德墨忒尔、匠神」——**少了两条**：
还配 **波塞冬（蒸汽 SteamBoon）**、**阿波罗（CoverRegenerationBoon）**、**赫拉（炽烈光环）**。
""",
    "source": ("Scripts/TraitData.lua:441（EchoBurnBoon）、:450（ManaRestoreDamageBoon）、"
               ":459（SteamBoon）、:468（BurnConsumeBoon）、:477（CoverRegenerationBoon）、"
               ":486（BurnRefreshBoon）、:540（DoubleMassiveAttackBoon）；"
               "Scripts/TraitData.lua:102-105（HeraLinkTraits / HestiaCoreTraits 组定义）；"
               "Game/Text/zh-CN/TraitText.zh-CN.sjson:3695 等（各条中文名与描述）"),
}

E2 = {
    "id": "h2_high_health_crit",
    "title": "第一滴血（HighHealthCritBoon）：对高生命/高护甲敌人的暴击率",
    "kind": "数值数据",
    "game": "hades2",
    "aliases": ["第一滴血", "破甲暴击", "对高护甲暴击", "HighHealthCritBoon",
                "高血量暴击", "生命护甲不低于80暴击", "第一滴血数值",
                "阿尔忒弥斯暴击", "猎神暴击"],
    "answer": """【第一滴血（HighHealthCritBoon）—— 对高生命/高护甲敌人的暴击】

TraitName：`HighHealthCritBoon`（Scripts/TraitData_Artemis.lua:114）
所属：阿尔忒弥斯（Artemis）系祝福，继承 `InPersonOlympianTrait` + `EarthBoon`

【核心数值】（TraitData_Artemis.lua:137-146）
```lua
AddOutgoingCritModifiers =
{
    TargetHighHealthChance = { BaseValue = 0.15 },      -- 基础暴击率 15%
    TargetHighHealthPercentThreshold = 0.8,             -- 阈值 80%
}
```
效果：敌人的**生命或护甲 ≥ 80%** 时，你对他有概率造成暴击。

【按稀有度的实际暴击率】（:118-136 的 RarityLevels 相乘）
| 稀有度 | 倍率 | 实际暴击率 |
|---|---|---|
| 普通 Common | ×1.0 | **15.0%** |
| 稀有 Rare | ×1.5 | **22.5%** |
| 史诗 Epic | ×2.0 | **30.0%** |
| 英雄 Heroic | ×2.5 | **37.5%** |

> 注意：15% 是 BaseValue，面板按 `LuckModifiedPercent` 显示，
> 所以实际数值还会受「幸运」类加成影响（TraitData_Artemis.lua:156）。

【关于「破甲暴击」这个叫法】
官方中文名是「第一滴血」，不是「破甲暴击」。
玩家说的「破甲」多半指 Hades II 的护甲（Armor）机制 ——
这条祝福确实同时吃**生命值**和**护甲**两个来源（描述原文：生命或护甲不低于 X%），
所以「打满护甲的敌人更容易被暴击」这个理解是对的。

【前置】
bot 曾引用「LootData.lua:3946」说需要一条 Artemis 系祝福 ——
但 `Scripts/LootData.lua` 一共只有 **2070 行**，:3946 越界，那条引用是错的。
前置应该去 `TraitRequirements`（TraitData.lua:121 起）查 `HighHealthCritBoon` 的条目。""",
    "source": ("Scripts/TraitData_Artemis.lua:114-165（HighHealthCritBoon 完整定义："
               "RarityLevels :118-136，TargetHighHealthChance=0.15 / "
               "TargetHighHealthPercentThreshold=0.8 :137-146）；"
               "Game/Text/zh-CN/TraitText.zh-CN.sjson:3355（中文名「第一滴血」与描述）；"
               "Scripts/LootData.lua 全文 2070 行（bot 引用的 :3946 越界）"),
}

P = os.path.join(KB, "data", "hades2_gap28.json")
doc = {"_readme": "11:55 用户核查 bot 回答补录：炉火全部双神配对（含赫拉）、"
                  "第一滴血数值（含「破甲暴击」俗称与假引用更正）。", "entries": [E1, E2]}
if os.path.exists(P):
    bak = P + ".bak-" + TS
    shutil.copy2(P, bak)
    print("\n旧文件备份:", os.path.basename(bak))
    old = json.loads(open(P, encoding="utf-8").read())
    have = {x["id"] for x in old.get("entries", [])}
    for e in doc["entries"]:
        if e["id"] in have:
            old["entries"] = [e if x["id"] == e["id"] else x for x in old["entries"]]
        else:
            old["entries"].append(e)
    doc = old
json.dump(doc, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] 写入", os.path.basename(P), "| 条目", len(doc["entries"]))
for x in doc["entries"]:
    print("   - %-26s %s" % (x["id"], x["title"][:56]))
