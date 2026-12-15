# -*- coding: utf-8 -*-
"""本轮（23:00）补 2 条 hades2 缺口：
1) h2_staff_special  女巫之杖特攻伤害 + 「物理/魔法」分类的真相（纠正 bot 的错误方向）
2) h2_duo_boon       双重祝福（Duo Boon）机制，含「双审批」这类错别字
"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

E1 = {
    "id": "h2_staff_special",
    "title": "女巫之杖（杖1）特攻：伤害数值与「物理/魔法」分类的真相",
    "kind": "数值数据",
    "game": "hades2",
    "aliases": ["杖1特攻", "杖特攻", "女巫之杖特攻", "杖1特攻打特效还是物理",
                "杖特攻伤害", "WeaponStaffBolt", "ProjectileStaffBall",
                "女巫之杖伤害类型", "杖1特殊", "魔杖特攻"],
    "answer": """【女巫之杖（杖1）特攻：伤害数值与「物理/魔法」分类的真相】

【先纠正一个常见误解】
Hades II 的数据层**没有「物理伤害 vs 魔法/特效伤害」这个分类字段**。
· `DamageType` 在二代只表示**阵营归属**，取值就三种：`Ally` / `Enemy` / `Neutral`
  （CombatLogic.lua 14 处、EnemyData.lua、AllyData.lua）
· 武器文件里出现的 `Physical` / `Magical` **全是音效路径名**，不是伤害属性：
  - WeaponData_Axe.lua:89  → `/SFX/Player Sounds/MelinoeAxePhysicalChargeUp`
  - WeaponData_Staff.lua:213 → `/SFX/Player Sounds/MelMagicalCharge`
  只是命名上暗示「斧偏物理、杖偏魔法」，不参与伤害结算。

【杖特攻的真实数值】
特攻弹体定义在 `Game/Projectiles/PlayerProjectiles.sjson`：

· **普通特攻** `ProjectileStaffBall`（:1616）
  - 继承 `1_BaseDamagingProjectile`
  - `Type = HOMING`（追踪弹）
  - **`Damage = 40`**
  - `DamageRadius = 0`（单体，没有范围）
  - `Range = 880`、`Speed = 5000`
  - 命中附带 `OnHitStun` 0.5 秒（禁移动/转向/攻击）
· **蓄力特攻** `ProjectileStaffBallCharged`（:1702）
  - **`Damage = 80`**
  - `DamageRadius = 330`（有范围爆炸，`BlastSpeed = 3000`）
  - `Range = 880`、`Speed = 780`

两者都 `UseVulnerability = true`（吃易伤加成）。

武器侧 `WeaponData_Staff.lua` 的 `WeaponStaffBolt`（:360）只放速度和冷却修饰
（`SpeedPropertyChanges`），伤害完全由上面的弹体数据决定。

【所以「算物理还是特效」怎么答】
数据层不区分，它就是**普通武器伤害（Damage）**：
· 普通特攻 40 基础伤害
· 蓄力特攻 80 基础伤害 + 330 半径
它没有独立的「元素/特效」乘区，也不是「物理」专属乘区 ——
boon 加成走的是通用武器伤害修饰（`WeaponSets` 里的特攻武器集合）。

【扫过但没找到「物理/魔法」分类的文件】
· `Scripts/WeaponData_Staff.lua`（561 行）—— Physical/Magical 仅 2 处，都是音效名
· `Scripts/WeaponData_Axe.lua`、`WeaponData_Dagger.lua` —— 同样只有音效名
· `Scripts/ProjectileData_Melinoe.lua` —— 只有震屏/音效/击退，无属性字段
· `Scripts/` 全局 `DamageType` 取值仅 Ally / Enemy / Neutral
· `Game/Projectiles/PlayerProjectiles.sjson` —— 无 DamageType / Element 字段""",
    "source": ("Game/Projectiles/PlayerProjectiles.sjson:1616-1675（ProjectileStaffBall，"
               "Damage=40/DamageRadius=0/OnHitStun）；:1702-1760（ProjectileStaffBallCharged，"
               "Damage=80/DamageRadius=330）；"
               "Scripts/WeaponData_Staff.lua:360-400（WeaponStaffBolt）；"
               "Scripts/WeaponData_Staff.lua:213（Magical 仅为音效名）；"
               "Scripts/WeaponData_Axe.lua:89（Physical 仅为音效名）；"
               "Scripts/CombatLogic.lua（DamageType 仅阵营）"),
}

E2 = {
    "id": "h2_duo_boon",
    "title": "双重祝福（Duo Boon）在 Hades II 里的机制与出现条件",
    "kind": "系统机制",
    "game": "hades2",
    "aliases": ["双重祝福", "双神祝福", "双审批", "双神户", "DuoBoon", "Duo Boon",
                "双重祝福怎么出", "双重祝福条件", "IsDuoBoon", "双审批是什么"],
    "answer": """【双重祝福（Duo Boon）在 Hades II 里是什么】

官方中文就叫「**双重祝福**」（HelpText.zh-CN.sjson:8940）。
玩家口语里也说「双神祝福」；打字或语音识别常变成「**双审批**」「双神户」，指的是同一个东西。

【代码标识】
TraitData 里用 `IsDuoBoon = true` 标记（例：TraitData_Talent.lua:533）。
判定统一走 `GameStateRequirements`：
SpellLogic.lua:146 / :2830、SpellScreenLogic.lua:296、UpgradeChoiceLogic.lua:429。

【出现条件（以波塞冬那条为例，TraitData_Talent.lua:529-553）】
```lua
PotionPoseidonTalent =
{
    InheritFrom = { "LegendaryTalent", "SpellTalentTrait", "ForceDuoAppearanceTrait" },
    IsDuoBoon = true,
    LinkedGod = "PoseidonUpgrade",
    GameStateRequirements =
    {
        NamedRequirements = { "SeleneDuosUnlocked" },
        OrRequirements =
        {
            { { PathTrue = { "CurrentRun", "Hero", "MetGods", "PoseidonUpgrade" } } },
            { { PathTrue = { "CurrentRun", "Hero", "TraitDictionary", "ForcePoseidonBoonKeepsake" } } },
        },
    },
}
```
拆开就是两条：
1. **先解锁 `SeleneDuosUnlocked`**（塞勒涅双重祝福的前置解锁）
2. 满足其一即可：
   - 本局**遇见过**对应神（`MetGods.<神>Upgrade`）
   - 或带着**能强制该神出现**的信物（`Force<神>BoonKeepsake`）

【同一套结构在其它神上完全一致】
· `PotionPoseidonTalent`（:529）→ Poseidon
· `PotionDemeterTalent`（:920）→ Demeter
· `LaserApolloTalent`（:1265）→ Apollo
都是 `NamedRequirements = { "SeleneDuosUnlocked" }`
+ `MetGods.<神>Upgrade` 或 `Force<神>BoonKeepsake` 的 OrRequirements。

【实用结论】
想刷某条双重祝福：先确认已经解锁 SeleneDuosUnlocked，
然后本局把对应的神跑一遍（或戴强制该神的信物），它才有机会进池。

注：一代（Hades I）也有双重祝福，但标记与判定是另一套实现；
问「双重祝福」时先说清是哪一代，避免答串。""",
    "source": ("Scripts/TraitData_Talent.lua:529-553（PotionPoseidonTalent 的 IsDuoBoon 与 "
               "GameStateRequirements）；:920-944（Demeter）；:1265-1289（Apollo）；"
               "Scripts/SpellLogic.lua:146 与 :2830（IsDuoBoon 的资格判定）；"
               "Game/Text/zh-CN/HelpText.zh-CN.sjson:8940（官方译名「双重祝福」）"),
}

P = os.path.join(KB, "data", "hades2_gap23.json")
doc = {"_readme": "23:00 巡检补录：女巫之杖特攻伤害（含「物理/魔法」分类真相）、"
                  "双重祝福 Duo Boon 机制。均带源码行号。",
       "entries": [E1, E2]}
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
json.dump(doc, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] 写入", os.path.basename(P), "| 条目", len(doc["entries"]))
for e in doc["entries"]:
    print("   - %-22s [%s] %s" % (e["id"], e["game"], e["title"][:52]))
