# -*- coding: utf-8 -*-
"""本轮（22:00）补 3 条真实缺口条目：
1) enemy_shadebow_unit   强弓手 ShadeBowUnit（含「射几箭查不到」的清扫记录）
2) aspects_ui_unlock     武器形态界面怎么开（纠正 bot 之前「泰坦之血够就能献」的错误说法）
3) val_aphrodite_secondary  爱神特攻倍率（1.8 × 稀有度倍率）
另给 val_rarity_multiplier 补「爱神特攻」类别名。
"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

E1 = {
    "id": "enemy_shadebow_unit",
    "title": "强弓手（ShadeBowUnit / Strongbow）：至福乐土远程敌人",
    "kind": "社区常识",
    "game": "hades1",
    "aliases": ["强弓手", "ShadeBowUnit", "Strongbow", "强弓手射几箭", "强弓手怎么打",
                "强弓手在哪", "弓箭手", "至福乐土的弓手", "Exalted 弓手", "崇高弓手"],
    "answer": """【强弓手 = ShadeBowUnit，英文名 Strongbow】
至福乐土的远程敌人，属于「Exalted（崇高者）」系（音效路径 /SFX/Enemy Sounds/Exalted/）。

【基础数值】（Scripts/EnemyData.lua:6280-6324）
· 血量 450（MaxHealth = 450），血条类型 Medium
· 武器：ShadeBowRanged（WeaponOptions = { "ShadeBowRanged" }）
· 被缴械后改用 ShadeBowSideDash（侧闪）
· 死亡后掉落弓（SpawnObstaclesOnDeath = { Name = "EnemyBow" }）
· 出场遭遇 ShadeBowUnitIntro，EncounterData.lua:2575 一次刷 2 个

【行为参数】（Scripts/WeaponData.lua:3444-3500，ShadeBowRanged 的 AIData）
· 攻击距离 920，开火瞄准距离 1100
· 蓄力 1.35 秒（PreAttackDurationMin = PreAttackDurationMax = 1.35，固定不变）
· 出手前摇 0.5 秒（PreFireDuration）
· 攻击后硬直 1.0 秒（PostAttackDuration）
· 蓄力时会持续跟踪你（AITrackTargetDuringCharge = true）
· 但开火瞬间不再转向（AIAngleTowardsPlayerWhileFiring = false）
· 必须有视线才开火（AIRequireProjectileLineOfSight = true，缓冲 150）
· 打完躲掩体：PostAggroAI = HideAndPeekAI，躲 1.7 秒（TakeCoverDuration），
  贴掩体距离 250（CoverHugDistance），被发现后仇恨 ×3（PeekAggroMultiplier）

【怎么打】
蓄力 1.35 秒 + 前摇 0.5 秒 ≈ 1.9 秒的明显预兆，看到它拉弓就该动。
开火瞬间它不转向，所以横向移动就能躲掉。
躲完它会缩到掩体后面 1.7 秒 —— 这是你贴脸或输出的窗口。

【「一次射几箭」——这一项查不到，如实说明扫过哪些文件】
· Scripts/WeaponData.lua:3444 —— ShadeBowRanged 定义块里只有
  HitScreenshake、HitSimSlowParameters、AIData、Sounds，
  **没有 NumProjectiles / Projectile / ProjectileAngle 任何字段**
  （这三个词在整个 WeaponData.lua 里各 0 处命中）
· Scripts/EnemyData.lua:6280 —— 单位定义只给了武器名，不含射击参数
· 没有 ProjectileData.lua 这个文件；grep ShadeArrow 全库 0 处
→ 箭的生成参数不在解包出的脚本资源里，判断在引擎层或未解包的 projectile 表。
   面板上的实际箭数以游戏内为准，我不编数字。""",
    "source": ("Scripts/EnemyData.lua:6280-6324（单位定义，MaxHealth/WeaponOptions/AIData）；"
               "Scripts/WeaponData.lua:3444-3500（ShadeBowRanged 武器定义）；"
               "Scripts/EncounterData.lua:2575（ShadeBowUnitIntro 遭遇）；"
               "Scripts/CodexData.lua:1046（图鉴条目）"),
}

E2 = {
    "id": "aspects_ui_unlock",
    "title": "武器形态界面怎么开（AspectsUnlocked 的两个条件）",
    "kind": "社区常识",
    "game": "hades1",
    "aliases": ["形态界面怎么开", "武器形态界面", "武器形态界面怎么解锁",
                "形态界面在哪", "怎么解锁武器形态", "AspectsUnlocked",
                "泰坦之血怎么用", "形态怎么开", "武器架形态页"],
    "answer": """【武器形态界面怎么开】

两个条件**都要**满足（Scripts/GameStateFlagData.lua:13-17）：

1. **六把武器全部解锁**
   冥界之刃、永恒之矛、混沌之盾、索心弓、双子之拳、狮鹫坚炮
   （RequiredWeaponsUnlocked 列表里就是这六把，缺一把都不行）
2. **生涯累计获得过至少 1 个泰坦之血**
   （RequiredLifetimeResourcesGainedMin = { SuperLockKeys = 1 }）

满足后，冥府大厅的武器架会多出「形态」页，在那里用泰坦之血「献给」武器即可升级形态。

【运行时校验】
Scripts/RoomManager.lua:1534-1536
```
if GetNumUnlockedWeaponUpgrades() > 0 then
    GameState.Flags.AspectsUnlocked = true
end
```

【数据侧前置】
Scripts/WeaponUpgradeData.lua:3-6 给整个形态表挂了
`DefaultGameStateRequirement = { RequiredTrueFlags = { "AspectsUnlocked" } }`，
这个 flag 没置真之前，24 个形态条目整体不可见。

【常见误解】
「泰坦之血够就能献」**不成立** —— 得先把六把武器凑齐（每把用 1 把冥府钥匙解锁）。
泰坦之血主要来自：骷髅商人的交易、混沌之门奖励、部分房间奖励、冥府承包商。""",
    "source": ("Scripts/GameStateFlagData.lua:13-17（AspectsUnlocked 的解锁条件）；"
               "Scripts/RoomManager.lua:1534-1536（运行时置真）；"
               "Scripts/WeaponUpgradeData.lua:3-6（形态数据的 flash 前置）"),
}
# 修一个笔误
E2["source"] = E2["source"].replace("flash 前置", "flag 前置")

E3 = {
    "id": "val_aphrodite_secondary",
    "title": "爱神特攻（心碎乱舞）的伤害倍率：1.8 × 稀有度倍率",
    "kind": "数值数据",
    "game": "hades1",
    "aliases": ["爱神特攻", "心碎乱舞", "爱神特攻倍率", "爱神特攻伤害",
                "AphroditeSecondaryTrait", "爱神特殊攻击", "爱神特攻数值",
                "纱线让爱神特攻涨多少", "爱神特攻吃稀有度吗"],
    "answer": """【爱神特攻（心碎乱舞）的伤害倍率】

TraitName：`AphroditeSecondaryTrait`（Scripts/TraitData.lua:8115）
继承 `ShopTier1Trait`（Scripts/TraitData.lua:14）

【两层相乘，不是一个固定数字】

① **基础倍率**：`BaseValue = 1.8`，且 `SourceIsMultiplier = true`（乘算）
   —— Scripts/TraitData.lua:8121-8131 的 `ValidWeaponMultiplier`

② **稀有度倍率**：来自 `ShopTier1Trait` 的 `RarityLevels`（Scripts/TraitData.lua:17-32）
   | 稀有度 | 倍率 |
   |---|---|
   | 普通 Common | ×1.0 |
   | 稀有 Rare | ×1.3 ~ ×1.5 |
   | 史诗 Epic | ×1.8 ~ ×2.0 |
   | 英雄 Heroic | ×2.3 ~ ×2.5 |

**实际倍率 = 1.8 × 稀有度倍率**

面板按 `Format = "PercentDelta"` 显示（TraitData.lua:8138），
所以你在游戏里看到的是相对基准的百分比增量，不是这个 1.8 本身。

【所以「纱线让爱神特攻涨多少」】
纱线不是加概率，是把下一个祝福**提一档**（`AddSuperRarityBoost`，Interactables.lua:658），
即把上面第 ② 层换到下一档：

· 普通：1.8 × 1.0 = **1.8 倍**
· 提到稀有：1.8 × 1.3~1.5 = **2.34 ~ 2.7 倍**
· 再提到史诗：1.8 × 1.8~2.0 = **3.24 ~ 3.6 倍**
· 提到英雄：1.8 × 2.3~2.5 = **4.14 ~ 4.5 倍**

注意稀有以上是**区间**，同一档每次也不完全一样（Min/Max 不同）。""",
    "source": ("Scripts/TraitData.lua:8115-8141（AphroditeSecondaryTrait 定义，BaseValue=1.8、"
               "SourceIsMultiplier=true、Format=PercentDelta）；"
               "Scripts/TraitData.lua:14-32（ShopTier1Trait 的 RarityLevels 各档倍率）；"
               "Scripts/Interactables.lua:658（纱线 AddSuperRarityBoost）；"
               "Scripts/Game/Text/zh-CN/HelpText.zh-CN.sjson（心碎乱舞的官方描述）"),
}

P = os.path.join(KB, "data", "enemies_gap22.json")
doc = {"_readme": "22:00 巡检补录：强弓手 ShadeBowUnit / 形态界面解锁条件 / 爱神特攻倍率。"
                  "三条都基于源码行号，查不到的项已写明扫过哪些文件。",
       "entries": [E1, E2, E3]}
if os.path.exists(P):
    bak = P + ".bak-" + TS
    shutil.copy2(P, bak)
    print("旧文件备份:", os.path.basename(bak))
    old = json.loads(open(P, encoding="utf-8").read())
    have = {e["id"] for e in old.get("entries", [])}
    for e in doc["entries"]:
        if e["id"] in have:
            old["entries"] = [e if x["id"] == e["id"] else x for x in old["entries"]]
        else:
            old["entries"].append(e)
    doc = old
with open(P, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print("[OK] 写入", os.path.basename(P), "| 条目", len(doc["entries"]))
for e in doc["entries"]:
    print("   - %-26s %s" % (e["id"], e["title"][:50]))

# ---- 给 val_rarity_multiplier 补别名 ----
P2 = os.path.join(KB, "data", "rarity_multiplier.json")
d2 = json.loads(open(P2, encoding="utf-8").read())
ADD = ["爱神特攻", "心碎乱舞", "爱神特攻倍率", "AphroditeSecondaryTrait"]
n = 0
for e in d2.get("entries", []):
    if e.get("id") != "val_rarity_multiplier":
        continue
    al = list(e.get("aliases") or [])
    before = len(al)
    for a in ADD:
        if a not in al:
            al.append(a)
    e["aliases"] = al
    n = len(al) - before
    print("val_rarity_multiplier 别名 %d -> %d (+%d)" % (before, len(al), n))
if n:
    bak2 = P2 + ".bak-alias-" + TS
    shutil.copy2(P2, bak2)
    json.dump(d2, open(P2, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("[OK] 写回 rarity_multiplier.json | 备份", os.path.basename(bak2))
