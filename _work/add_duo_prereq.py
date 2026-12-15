# -*- coding: utf-8 -*-
"""补条目：Hades II 双重祝福的前置怎么查（TraitRequirements / OneFromEachSet）。
修正 bot 15:44 那句「库里没有成表，我给不了清单」。
"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

E = {
    "id": "h2_duo_prereq",
    "title": "Hades II 双重祝福的前置怎么查（TraitRequirements / OneFromEachSet）",
    "kind": "系统机制",
    "game": "hades2",
    "aliases": ["双重祝福前置", "双神祝福前置", "双神前置祝福", "双重祝福需要什么",
                "双重祝福清单", "双神祝福成表", "TraitRequirements", "OneFromEachSet",
                "双重祝福怎么凑", "哪两条前置祝福", "双神祝福条件"],
    "answer": """【Hades II 双重祝福的前置怎么查】

【数据位置】
`Scripts/TraitData.lua` 的 `TraitRequirements` 表（从 **:121** 开始）。
这就是「每个祝福要什么前置」的总表 —— 包括双神祝福。

【两种写法】
```lua
TraitRequirements =
{
    -- ① 普通祝福：任选其一即可
    WeakPotencyBoon = { OneOf = LinkedTraitData.AphroditeWeakTraits },

    -- ② 双神祝福：每组各取一个，「且」的关系，全部凑齐才出
    LightningVulnerabilityBoon =            -- TraitData.lua:565
    {
        OneFromEachSet =
        {
            LinkedTraitData.PoseidonKnockbackAmplifyTraits,   -- 波塞冬组
            { "ZeusWeaponBoon", "ZeusSpecialBoon", },          -- 宙斯组
        },
    },
}
```

【读法】
· `OneOf` = 任选其一
· `OneFromEachSet` = **每个子组各选一个**，组与组之间是「且」
· 子组里出现不同神的 boon 前缀（`Aphrodite` / `Apollo` / `Demeter` / `Hephaestus` /
  `Hera` / `Hestia` / `Poseidon` / `Zeus`）→ 这条就是双神祝福

【规模】
· `TraitData.lua` 里共 **46 个** `OneFromEachSet` 条目，其中跨神的即双神祝福
· `TraitData_Talent.lua` 另有 **9 个** `IsDuoBoon = true`（月咒相关的双神天赋），
  例如 `PotionPoseidonTalent`（:529）、`TimeSlowDemeterTalent`（:919）、
  `LaserApolloTalent`（:1265）

【常用的前置组定义在哪】
`TraitData.lua` 的 `LinkedTraitData`（:104-119 一带），例如：
· `PoseidonKnockbackAmplifyTraits = { "PoseidonCastBoon", "PoseidonStatusBoon" }`
· `ZeusBoltTraits = { "ZeusWeaponBoon", "ZeusSpecialBoon", "ZeusCastBoon", "ZeusSprintBoon", ... }`
· `PoseidonCoreTraits` / `ZeusCoreTraits` / `HestiaCoreTraits` 等 20+ 组
`OneFromEachSet` 里可以直接引用这些组名，不用展开。

【更正一条旧说法】
之前答过「库里没有双神前置的成表，给不了清单」——**这句是错的**。
`TraitRequirements` 就是那张表，只是它按祝福名分散存放，不是一张独立的对照表。
想知道某条双神祝福要什么，去 `TraitRequirements` 里搜那条祝福的名字即可。""",
    "source": ("Scripts/TraitData.lua:121（TraitRequirements 表起点）；:129-136（RandomStatusBoon 的 "
               "OneFromEachSet 样本）；:565-567（LightningVulnerabilityBoon，跨 Poseidon/Zeus）；"
               ":104-119（LinkedTraitData 的前置组定义）；"
               "Scripts/TraitData_Talent.lua:529/919/1265/1834/2110/2449/2719/3025/3285"
               "（9 个 IsDuoBoon 条目）"),
}

P = os.path.join(KB, "data", "hades2_gap27.json")
doc = {"_readme": "11:45 全量重查补录：双重祝福前置的查法（修正旧说法）。", "entries": [E]}
if os.path.exists(P):
    bak = P + ".bak-" + TS
    shutil.copy2(P, bak)
    print("旧文件备份:", os.path.basename(bak))
    old = json.loads(open(P, encoding="utf-8").read())
    have = {x["id"] for x in old.get("entries", [])}
    if E["id"] in have:
        old["entries"] = [E if x["id"] == E["id"] else x for x in old["entries"]]
    else:
        old["entries"].append(E)
    doc = old
json.dump(doc, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] 写入", os.path.basename(P), "| 条目", len(doc["entries"]))
for x in doc["entries"]:
    print("   - %-22s %s" % (x["id"], x["title"][:52]))
