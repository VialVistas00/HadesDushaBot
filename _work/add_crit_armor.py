# -*- coding: utf-8 -*-
"""建 h1_crit_armor（破甲暴击 = CriticalBufferMultiplierTrait，Artemis）
并从 h2_high_health_crit 摘掉「破甲暴击」等误挂别名。
"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

E = {
    "id": "h1_crit_armor",
    "title": "破甲暴击（CriticalBufferMultiplierTrait）：暴击对护甲造成更高伤害",
    "kind": "数值数据",
    "game": "hades1",
    "aliases": ["破甲暴击", "暴击打护甲", "对护甲暴击伤害", "CriticalBufferMultiplierTrait",
                "破甲", "猎神破甲暴击", "阿尔忒弥斯破甲", "暴击对护甲",
                "CriticalHealthBufferMultiplier", "破甲暴击数值"],
    "answer": """【破甲暴击 —— 暴击对护甲造成更高伤害】

**这是《Hades I》的猎神（阿尔忒弥斯 Artemis）祝福**
TraitName：`CriticalBufferMultiplierTrait`（Scripts/TraitData.lua:6628）
确认依据：定义里写着 `Icon = "Boon_Artemis_09"` —— Artemis 的祝福图标。

【效果原文】（Game/Text/zh-CN/HelpText.zh-CN.sjson:1529）
> 暴击对护甲造成更高伤害。
> 暴击对护甲伤害提升：X%

【数值】（TraitData.lua:6632-6640）
```lua
CriticalHealthBufferMultiplier =
{
    BaseValue = 2,
    SourceIsMultiplier = true,
    IdenticalMultiplier = { Value = DuplicateMultiplier },
}
```
`BaseValue = 2` 表示**基础是 2 倍**（面板按 `PercentDelta` 显示为 +100%）。

【稀有度倍率】（继承 ShopTier2Trait，TraitData.lua:42-68）
| 稀有度 | 档位倍率 | 实际对护甲暴击倍率 |
|---|---|---|
| 普通 Common | ×1.0 | **2.0 倍**（+100%）|
| 稀有 Rare | ×1.3 ~ 1.5 | **2.6 ~ 3.0 倍** |
| 史诗 Epic | ×2.0 ~ 2.5 | **4.0 ~ 5.0 倍** |
| 英雄 Heroic | ×2.5 ~ 2.7 | **5.0 ~ 5.4 倍** |

【实际调用点】（这才是它怎么生效的）
`Scripts/Combat.lua:1080`：
```lua
healthBufferDamageMultiplier = healthBufferDamageMultiplier
    + GetTotalHeroTraitValue( "CriticalHealthBufferMultiplier", ... )
```
`HealthBuffer` 就是敌人的**护甲条**（`RoomManager.lua:4094` 也用 `HealthBufferMultiplier`）。
所以这条祝福干的事是：**当你打出暴击、且目标还有护甲条时，对护甲条的那部分伤害按上表倍率放大。**

【容易混的两条】
· 「干净利落」`ArtemisCriticalTrait`（:6585）—— 普攻暴击**伤害本身** +15%（不分护甲）
· 「破甲暴击」`CriticalBufferMultiplierTrait`（:6628）—— 暴击**对护甲条**的伤害 × 2 起
两者都在 Artemis 系，但作用对象不同：一个管暴击伤害，一个只管烧护甲。

【别和二代的搞混】
《Hades II》有一条「第一滴血」（`HighHealthCritBoon`），效果是
「敌人生命**或护甲**不低于 80% 时有概率被暴击」——那是**暴击率**，不是对护甲伤害倍率。
「破甲暴击」是**一代**的，别混。""",
    "source": ("Scripts/TraitData.lua:6628-6649（CriticalBufferMultiplierTrait 定义，"
               "Icon=Boon_Artemis_09、BaseValue=2、SourceIsMultiplier=true）；"
               ":42-68（ShopTier2Trait 的 RarityLevels）；"
               "Scripts/Combat.lua:1080（实际调用点：healthBufferDamageMultiplier）；"
               "Scripts/RoomManager.lua:4094（HealthBufferMultiplier 语义）；"
               "Game/Text/zh-CN/HelpText.zh-CN.sjson:1529（中文名「破甲暴击」与描述）"),
}

# 1) 建新条目
P = os.path.join(KB, "data", "hades1_gap29.json")
doc = {"_readme": "11:55 用户纠正补录：破甲暴击是一代猎神祝福（CriticalBufferMultiplierTrait）。",
       "entries": [E]}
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

# 2) 从 h2_high_health_crit 摘掉误挂的别名
P2 = os.path.join(KB, "data", "hades2_gap28.json")
DROP = {"破甲暴击", "对高护甲暴击", "第一滴血数值", "阿尔忒弥斯暴击", "猎神暴击"}
if os.path.isfile(P2):
    d2 = json.loads(open(P2, encoding="utf-8").read())
    changed = False
    for e in d2.get("entries", []):
        if e.get("id") != "h2_high_health_crit":
            continue
        before = len(e.get("aliases") or [])
        e["aliases"] = [a for a in (e.get("aliases") or []) if a not in DROP]
        after = len(e["aliases"])
        if before != after:
            changed = True
            print("h2_high_health_crit aliases: %d -> %d（摘掉 %d 个）" % (before, after, before - after))
            print("  保留:", e["aliases"])
    if changed:
        bak2 = P2 + ".bak-alias-" + TS
        shutil.copy2(P2, bak2)
        json.dump(d2, open(P2, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("[OK] 已修正 hades2_gap28.json | 备份", os.path.basename(bak2))
