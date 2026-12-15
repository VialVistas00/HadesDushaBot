# 剩余缺口清单（R29 + R30 之后）

更新时间：2026-11-27 05:57
来源：`D:\hades-kb\_work\gaps_report.md`（`--full` 口径）

## 一、已完成（不要再做）

| 轮次 | 内容 | 结果 |
|---|---|---|
| R29 | 库缺前 10 条（惩罚契约 3 + 形态 4 + 资源 3） | 已补齐 |
| R29 | 重复推脱 3 个主题（纱线 / 欧律狄刻 / 第四层狗粮） | 已查源码并成文 |
| R29 | 用户质疑「盾2/盾3 写反」 | 24 形态全量核对，0 差异 |
| R30 | 世界升级 Cost 55 条 + 形态 Cost 42 条 | `tools/fill_costs.py` 生成 |
| R30 | 资源获取途径 45 条（含 7 条 kind 错标修正） | `tools/fill_resources.py` 生成 |
| R30 | 赏金试炼 33 条（难度/武器/信物/奖励/限制） | `tools/fill_bounties.py` 生成 |
| R30 | 2 条伪试炼（RewardStoreOverrides / RandomMetaUpgradeCostTotal） | 已写说明条目 |

**库内条目缺数值：178 → 45**

## 二、剩余 45 条：资源类，脚本侧无数值（预期内）

全部是 hades2 的矿石/植物/炼金/货币类，例如：

```
OreIMarble 大理石 / OreFSilver 银矿 / OreNBronze 青铜 / OreQScales 蛇鳞 / OrePAdamant 精金
PlantHMyrtle 香桃木 / PlantNMoss 青苔 / PlantNGarlic 大蒜 / PlantOMandrake 曼德拉草 / PlantPOlive 橄榄
MixerIBoss 玄象砂 / MixerNBoss 羊毛 / MixerPBoss 羽毛 / MixerQBoss 虚空之眼 / MixerShadow 暗影
GiftPoints 蜜露 / SuperGiftPoints 仙酒 / MetaFabric 命运丝线 / CardUpgradePoints 月尘 / GemPoints 宝石
```

这些条目现在都带「获取途径 + 用途 + 游戏内文案 + 出处」，
但**掉落量与概率在引擎权重表，不在 Lua 脚本里**，所以 `scan_gaps.py` 仍判「通篇无数字」。

处理原则：**不给检测器加白名单**（开口子会掩盖真缺口）。下轮看到这批可以直接跳过。

## 三、待处理的硬推脱（7 条，R29 遗留）

| # | 用户问题 | 建议入口 |
|---|---|---|
| 1 | 「伴偶炸老爹」是哪个伴偶的什么机制 | `CompanionData` / `AllyData` 里对 Hades 战可用的召唤；「炸」可能是 Ares 系或 `*BombTrait` |
| 2 | Hades 2 三头犬「追逐战」删没删 | 只能答源码现状（`InfestedCerberus` / `BossInfestedCerberus02` 存在），版本史需外部资料 |
| 3 | 「马头」是哪个角色 | 让用户给英文 ID；可能是 Satyr / Centaur 系 |
| 4 | 「黑弓」指什么 | 弓形态无「黑」；可能是罗摩形态或 Erebus 敌人 |
| 5 | 强弓手一次射几箭 | `ShadeBowUnit` → `EnemyData` 的攻击定义（`WeaponName` / `FireInterval`） |
| 6 | 墨利诺厄与扎格列欧斯差几岁 | 官方无年龄数字，只能给 `CodexData_Hades_01` 的世界观线索 |
| 7 | 杖1（女巫之杖扎格列欧斯形态）特攻伤害类型 | hades2 `WeaponData` / `ProjectileData` 里 `WeaponStaffSpecial` 的 `DamageType` |

## 四、配方未命中（5 组，R29 遗留）

1. **矛2 / 阿喀琉斯形态** —— 条目已存在（`SpearTeleportTrait`），需补别名「矛2 阿喀琉斯」「第二形态 阿喀琉斯」
2. **双重祝福为何不出现在双神房** —— 查 `DuoExclusion` / `DuoBoonRequirements`，值得单写一条系统机制
3. **美狄亚祝福 / 解锁**（hades2）—— 查 `MedeaBoon` 与信物
4. **提丰打法 / 血量阶段**（hades2）—— 查 `Typhon` 的 `EnemyData` 与 `EncounterData`
5. **命运三女神 / 混沌之门怎么开**（hades1）—— 查 `Fates` 房间与 `ChaosGate` 开启条件
