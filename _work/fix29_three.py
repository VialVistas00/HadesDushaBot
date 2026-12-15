# -*- coding: utf-8 -*-
"""修正三条冲突/错误条目：
1) fix_20261127_yarn.json: sys_yarn_rarity_boost -> 正确机制（RarityBonus 加概率，不是提档）
2) yarn_final.json: 删除 val_yarn_final（与 1 矛盾且主结论错误）
3) hades1_gap26.json: h1_cerberus_treat -> 真实出现规律（D_Reprieve01 / CerberusKey）
"""
import json, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

W = r'D:\数据文件\项目\Hades杜莎bot\_work'

# ---------- 1) 纱线 ----------
YARN_ANSWER = """【阿里阿德涅的纱线 = TemporaryBoonRarityTrait（TraitData.lua:20083）】

它是卡戎之井卖的辅助道具：Cost = 70 冥币、RemainingUses = 1（用一次就没了）。
效果是**给下一个神赐祝福的稀有度掷骰加值**，不是「档位 +1」：

RarityBonus = { RareBonus = 1, EpicBonus = 0.25, LegendaryBonus = 0.1 }

这三个数在 GetRarityChances（RoomManager.lua:2748-2764）里被直接累加到对应档位的掷骰值：
  rareRoll      += 1        → 稀有档 +100 个百分点
  epicRoll      += 0.25     → 史诗档 +25 个百分点
  legendaryRoll += 0.1      → 传说档 +10 个百分点

然后按 传说 → 英雄 → 史诗 → 稀有 的顺序依次 RandomChance（TraitScripts.lua:1680-1692），
RandomChance 是 rng:Random() <= chance（Random.lua:143-146），所以稀有档 chance ≥ 1 必中。
全部落空才降到普通。

【所以实际效果】
· 下一个祝福**至少稀有**（稀有档 10% + 100% → 必中）
· 同时传说 +10 个百分点、史诗 +25 个百分点
· 基础概率（未计虚空之镜加成）：稀有 10%、史诗 5%、传说 12%、英雄 0（HeroData.lua:147-158，需已通关 2 次才启用这组值）
· 按这组基础值折算：传说约 22%、史诗约 23%、稀有约 55%

【勘误：之前两种说法都是错的】
1. 把 RarityBonus 读成「当前档位→下一档的概率」（普通→稀有 100%、稀有→史诗 25%、史诗→英雄 10%）——
   错。它是「该祝福出场时落在这个档位的掷骰值」，和祝福当前的档位无关；
   而且 LegendaryBonus 对应的是传说档，不是英雄档。
2. 说「纱线走 AddSuperRarityBoost → GetUpgradedRarity，是提一档」—— 也错。
   AddSuperRarityBoost 的唯一调用点是欧律狄刻的 EurydiceBuff（BuffFutureRarity，Interactables.lua:651-659），
   它挂的是 SuperTemporaryBoonRarityTrait（RemainingUses = 3），那个 trait 同样是 RarityBonus 型，
   根本不经过 GetUpgradedRarity。GetUpgradedRarity（Common→Rare→Epic→Heroic，Heroic/Legendary 返回 nil）
   是「把已拥有的祝福升一档」用的，属于欧律狄刻第一个选项那条路（AddRarityToTraits）。"""

YARN_ALIASES = [
    "纱线", "阿里阿德涅的纱线", "阿里阿德涅", "线团",
    "纱线提升多少", "纱线提多少", "纱线概率", "纱线数值",
    "稀有度提升多少", "提升稀有度多少",
    "纱线效果", "纱线机制", "纱线怎么用", "纱线加多少", "纱线具体数值", "纱线有什么用",
    "TemporaryBoonRarityTrait", "RarityBonus", "Ariadne", "yarn",
]

YARN_SOURCES = [
    "Scripts/TraitData.lua: 20083-20096（TemporaryBoonRarityTrait：Cost 70、RarityBonus = {1, 0.25, 0.1}、RemainingUses 1）",
    "Scripts/RoomManager.lua: 2710-2772（GetRarityChances：RarityBonus 累加到 Rare/Epic/Heroic/Legendary）",
    "Scripts/TraitScripts.lua: 1680-1692（Legendary → Heroic → Epic → Rare 依次 RandomChance）",
    "Scripts/Random.lua: 143-146（RandomChance = rng:Random() <= chance）",
    "Scripts/HeroData.lua: 147-158（BoonData 基础概率 0.10 / 0.05 / 0.12，RequiredMinCompletedRuns 2）",
    "Scripts/Interactables.lua: 649-661（EurydiceBuff / BuffFutureRarity → AddSuperRarityBoost）",
    "Game/Text/zh-CN/HelpText.zh-CN.sjson: 6056-6060（显示名「阿里阿德涅的纱线」）",
]

p1 = os.path.join(W, 'fix_20261127_yarn.json')
d1 = json.load(open(p1, encoding='utf-8'))
for e in d1['entries']:
    if e['id'] == 'sys_yarn_rarity_boost':
        e['title'] = '阿里阿德涅的纱线：真实效果（稀有度掷骰加值，不是提一档）'
        e['answer'] = YARN_ANSWER
        e['aliases'] = YARN_ALIASES
        e['sources'] = YARN_SOURCES
        print('[改] sys_yarn_rarity_boost')
json.dump(d1, open(p1, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# ---------- 2) 删除 val_yarn_final ----------
p2 = os.path.join(W, 'yarn_final.json')
d2 = json.load(open(p2, encoding='utf-8'))
before = len(d2.get('entries', []))
d2['entries'] = [e for e in d2.get('entries', []) if e.get('id') != 'val_yarn_final']
after = len(d2['entries'])
print(f'[删] val_yarn_final: {before} -> {after} 条')
json.dump(d2, open(p2, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# ---------- 3) 狗粮 ----------
CERB_ANSWER = """【结论：第四层「狗粮」= CerberusKey（萨提尔袋），固定在冥河歇息房 D_Reprieve01 生成，不是随机掉落】

【是什么】
· 物品：CerberusKey（ConsumableData.lua:641-648，InheritFrom BaseConsumable）
· 剧情上是萨提尔袋（Satyr Sack），玩家口语叫「狗粮」
· 用途：在 Boss 门（DoorId 547460）交给刻耳柏洛斯开门

【出现在哪】
房间 D_Reprieve01（RoomDataStyx.lua:592，InheritFrom BaseStyxWingEnd + BaseStyx）的
StartUnthreadedEvents 会 SpawnConsumables 一个 CerberusKey 到 DestinationId 543188（同文件 616-631）。
也就是说：只要这个房间出现，狗粮就必定在里面，不需要打怪掉落。

【出现概率（这是「规律」的核心）】
D_Reprieve01 带 ForceChanceByRemainingWings = true、AllowAsAnyWingEnd = true，
判定在 RunManager.lua:641-646：

  chance = 1 / (5 - CompletedStyxWings)
  if RandomChance(chance) then 出现 end

即每到「翼末」掷一次骰：
  已完成 0 翼 → 1/5 = 20%
  已完成 1 翼 → 1/4 = 25%
  已完成 2 翼 → 1/3 ≈ 33.3%
  已完成 3 翼 → 1/2 = 50%
  已完成 4 翼 → 1/1 = 100%（必出）
所以最坏情况走满 5 个翼，最后一个翼末必定是狗粮房。

【房间自身的门槛（RoomDataStyx.lua:604-608）】
  RequiredMinBiomeDepth = 7
  RequiredMinWingDepth = 3

【开门流程（NPCData.lua:6257-6311）】
首次交互触发 CerberusBossDoorUnlock01（UnlockDoor，DoorId 547460，RelockAllDoors = true），
之后进 CerberusBossDoorUnlockRepeatable01/02… 系列，台词与结算文本走 ClearedCerberus 系。

【之前为什么答不出】
之前只按「Cerberus / Treat / Food / Snack / DogFood」去 LootData、RoomData、EncounterData 里搜掉落表，
所以零命中 —— 因为它根本不是掉落物，而是房间事件里的固定生成（SpawnConsumables）。
正确入口是 RoomDataStyx.lua 的 D_Reprieve01 + RunManager.lua 的 ForceChanceByRemainingWings。"""

p3 = os.path.join(W, 'hades1_gap26.json')
d3 = json.load(open(p3, encoding='utf-8'))
for e in d3['entries']:
    if e['id'] == 'h1_cerberus_treat':
        e['title'] = '第四层狗粮（CerberusKey / 萨提尔袋）：冥河 D_Reprieve01 的出现规律与概率'
        e['answer'] = CERB_ANSWER
        e['aliases'] = [
            '狗粮', '冥府狗粮', '第四层狗粮', '喂狗', '给狗吃的',
            '狗粮出现规律', '狗粮怎么刷', '狗粮在哪', '冥河狗粮',
            'CerberusKey', 'CerberusTreat', 'HouseCerberusTreats01', 'Satyr Sack', '萨提尔袋',
            'D_Reprieve01',
        ]
        e['source'] = ('Scripts/RoomDataStyx.lua: 592-631（D_Reprieve01、SpawnConsumables CerberusKey → 543188）、604-608（BiomeDepth 7 / WingDepth 3）；'
                       'Scripts/RunManager.lua: 641-646（chance = 1/(5 - CompletedStyxWings)）；'
                       'Scripts/NPCData.lua: 6257-6311（CerberusBossDoorUnlock01 / Repeatable，DoorId 547460）；'
                       'Scripts/ConsumableData.lua: 641-648（CerberusKey）')
        e['sources'] = [
            'Scripts/RoomDataStyx.lua: 592-631（房间定义 + SpawnConsumables CerberusKey）',
            'Scripts/RoomDataStyx.lua: 604-608（RequiredMinBiomeDepth 7、RequiredMinWingDepth 3）',
            'Scripts/RunManager.lua: 641-646（ForceChanceByRemainingWings 概率公式）',
            'Scripts/NPCData.lua: 6257-6311（喂狗开 Boss 门）',
            'Scripts/ConsumableData.lua: 641-648（CerberusKey 消耗品）',
        ]
        print('[改] h1_cerberus_treat')
json.dump(d3, open(p3, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

print('done')
