# -*- coding: utf-8 -*-
"""修正 h1_crit_armor：破甲暴击是商店 2 档商品，无稀有度分级，固定 ×2；
只有重数会变（DuplicateMultiplier = -0.60）。删掉我上一版套上去的档位表。"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
P = os.path.join(KB, "data", "hades1_gap29.json")
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

NEW_ANSWER = """【破甲暴击 —— 暴击对护甲造成更高伤害（固定 ×2，不分级）】

**这是《Hades I》的猎神（阿尔忒弥斯 Artemis）祝福**
TraitName：`CriticalBufferMultiplierTrait`（Scripts/TraitData.lua:6628）
确认依据：定义里写着 `Icon = "Boon_Artemis_09"`。

【效果原文】（Game/Text/zh-CN/HelpText.zh-CN.sjson:1529）
> 暴击对护甲造成更高伤害。
> 暴击对护甲伤害提升：X%

【数值：固定 ×2，不吃稀有度】
```lua
-- TraitData.lua:6628-6649
CriticalBufferMultiplierTrait =
{
    Icon = "Boon_Artemis_09",
    InheritFrom = { "ShopTier2Trait" },        -- 商店 2 档商品，Cost = 60
    CriticalHealthBufferMultiplier =
    {
        BaseValue = 2,
        SourceIsMultiplier = true,
        IdenticalMultiplier = { Value = DuplicateMultiplier },
    },
}
```

**为什么不分级**（这是最容易搞错的地方）：
`Scripts/TraitScripts.lua:260` 里，稀有度乘算的前提是

```lua
if rarity ~= nil and traitData.RarityLevels ~= nil and traitData.RarityLevels[rarity] ~= nil ...
```

它继承的 `ShopTier2Trait`（TraitData.lua:41-68）**确实写了** Common 1.0 / Rare 1.3~1.5 /
Epic 2.0~2.5 / Heroic 2.5~2.7 这些档位 —— 但那是**商店商品的档位定义**，
而这条是**商店道具**，游戏里不会以「稀有版 / 史诗版破甲暴击」的形式出现，
调用时 `rarity = nil`，所以 `rarityMultiplier` 恒为 1。

**结论：对护甲暴击伤害恒为 ×2（面板 +100%），稀有/史诗/英雄都不抬。**

【唯一会变的是「重数」】
`IdenticalMultiplier = { Value = DuplicateMultiplier }`
而 `DuplicateMultiplier = -0.60`（TraitData.lua:2，文件顶部的 locals 区）。
即重复拿到同一件时按这个系数叠加，而不是替换。

【实际调用点】
`Scripts/Combat.lua:1080`：
```lua
healthBufferDamageMultiplier = healthBufferDamageMultiplier
    + GetTotalHeroTraitValue( "CriticalHealthBufferMultiplier", ... )
```
`GetTotalHeroTraitValue`（TraitScripts.lua:507-524）只做**累加**：
```lua
for k, trait in pairs( hero.Traits ) do
    if trait[propertyName] ~= nil then
        output = output + (trait[propertyName] - offset)
    end
end
```
——它完全不看 RarityLevels，所以「重数」是通过多次累加体现的。

`HealthBuffer` 就是敌人的护甲条（`RoomManager.lua:4094` 也用这个名字）。

【容易混的两条】
· 「干净利落」`ArtemisCriticalTrait`（:6585）—— **神赐祝福**，自己写了 RarityLevels
  （1.0 / 1.5 / 2.0 / 2.5），所以它**吃**档位；效果是普攻暴击伤害本身提升。
· 「破甲暴击」`CriticalBufferMultiplierTrait`（:6628）—— **商店道具**，固定 ×2，
  只管烧护甲。

【别和二代的搞混】
《Hades II》的「第一滴血」（`HighHealthCritBoon`）是「敌人生命或护甲不低于 80% 时
有概率被暴击」——那是**暴击率**，不是对护甲伤害倍率。"""

ba = P
if os.path.exists(ba):
    bak = ba + ".bak-fix-" + TS
    shutil.copy2(ba, bak)
    print("备份:", os.path.basename(bak))

doc = json.loads(open(P, encoding="utf-8").read())
n = 0
for e in doc["entries"]:
    if e["id"] != "h1_crit_armor":
        continue
    e["answer"] = NEW_ANSWER
    e["title"] = "破甲暴击（CriticalBufferMultiplierTrait）：暴击对护甲伤害固定 ×2，不分级"
    # 补别名
    al = list(e.get("aliases") or [])
    for a in ["破甲暴击不分级", "破甲暴击倍率", "破甲暴击固定2倍", "DuplicateMultiplier"]:
        if a not in al:
            al.append(a)
    e["aliases"] = al
    n += 1
    print("已改写:", e["id"])
    print("  aliases:", len(al))

json.dump(doc, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] 写回", os.path.basename(P), "| 改动 %d 条" % n)
