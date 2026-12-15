# 本轮未处理的历史缺口清单（供下一轮 / 人工接手）

生成时间：2026-11-27 05:10
来源：`D:\hades-kb\_work\gaps_report.md`（`--full` 口径，扫描窗 2026-10-28 起）

> 说明：增量窗口（`.last_scan`）已推进到本轮结束，`scan_gaps.py` 默认增量扫描**不会再报这些历史项**。
> 想继续处理，必须用 `--full`，并按下表逐项核对。

## 一、已在本轮处理（不要再做）

| 主题 | 处理结果 |
|---|---|
| `TemporaryBoonRarityTrait`（纱线）×2 | 已重写为 RarityBonus 掷骰加值，20/20 验证通过 |
| `AddSuperRarityBoost` ×2 | 已新建 `SuperTemporaryBoonRarityTrait` 条目并说明与 GetUpgradedRarity 无关 |
| `ClearedCerberus`（第四层狗粮）×2 | 已查明：`CerberusKey` 固定在 `D_Reprieve01`，概率 `1/(5−已完成翼数)` |
| 用户质疑「盾3盾2写反了」 | 24 形态全量核对 0 差异，库内正确；错在 11-26 10:09 的回答 |
| 库内条目缺数值（前 10 条） | 已全部补齐（hades1 三条惩罚契约 + hades2 四形态 + 三资源） |

## 二、待处理的硬推脱（17 条中未覆盖的部分）

| # | 时间 | 用户问题 | 当时缺什么 | 建议入口 |
|---|---|---|---|---|
| 1 | 11-26 06:07 | 「伴偶炸老爹」是什么 | 说法没对上号 | 查 `CompanionData` / `AllyData` 里对 Hades 战可用的伴偶；「炸」可能指 `*BombTrait` 或 Ares 系召唤 |
| 2 | 11-26 09:03 | Hades 2 三头犬「追逐战」删没删 | 版本改动史不在源码里 | 只能答「源码现状」：`InfestedCerberus` / `BossInfestedCerberus02` 存在；版本史需外部资料 |
| 3 | 11-26 10:33 | 「马头」是哪个角色 | 角色名没对上 | 可能是 `Satyr` 系或 `Centaur`；建议让用户给英文 ID |
| 4 | 11-26 13:36 | 「黑弓」 | 昵称没对上 | 弓形态里没有「黑」；可能是 `AspectOfRama`（罗摩）或 Erebus 敌人，需用户确认 |
| 5 | 11-26 13:37 | 强弓手一次射几箭 | 射击模式在 `EnemyData` 攻击定义 | `ShadeBowUnit` → 找它的 `WeaponName` / `AttackData` / `FireInterval`，能给出箭数与间隔 |
| 6 | 11-26 13:51 | 墨利诺厄与扎格列欧斯差几岁 | 官方无年龄数字 | 只能给世界观线索（`CodexData_Hades_01`），此题为「确实无数据」，应写清扫过哪些文件 |
| 7 | 11-26 14:50 | 杖1（女巫之杖扎格列欧斯形态）特攻伤害类型 | `DamageType` 字段没取到 | Hades 2 `WeaponData` / `ProjectileData` 里找 `WeaponStaffSpecial` 的 `DamageType` |

## 三、配方未命中（15 条）

主要集中在四组：

1. **矛 2 / 阿喀琉斯形态**（11-26 14:14）—— 形态条目已存在（`SpearTeleportTrait`），未命中原因应是问法里带「矛 第二形态 阿喀琉斯」这种混写；建议补别名「矛2 阿喀琉斯」「第二形态 阿喀琉斯」。
2. **双重祝福为什么不能出现在双神房**（11-27 04:30）—— 需查 `DuoExclusion` / `DuoBoonRequirements` 相关逻辑，属于「双神房只给普通祝福」的机制，值得单独写一条系统机制。
3. **美狄亚祝福 / 解锁**（11-27 04:32，Hades 2）—— 查 `MedeaBoon` / `Medea` 相关 TraitData 与信物。
4. **提丰打法 / 血量阶段**（11-27 04:49，Hades 2）—— 查 `Typhon` 的 `EnemyData` 血量、阶段切换与 `EncounterData`。
5. **命运三女神 / 混沌之门怎么开**（11-27 04:50，Hades 1）—— 查 `Fates` 相关房间与 `ChaosGate` 开启条件（`MetaUpgrade` / `RequiredTextLines`）。

## 四、库内条目缺数值（剩余 178 条）

本轮已清 10 条（188 → 178）。剩余集中在这几类，建议下一轮按 kind 批量处理：

- hades2 `武器/形态商店`：各形态的解锁 Cost（脚本里都有 `Cost = { ... }`，可批量提取）
- hades2 `资源`：Ore/Plant/Mixer 系列的获取途径（`*_Details` 文本里都有）
- hades1 `虚空之镜升级`：CostTable 与 ChangeValue（`MetaUpgradeData.lua` 批量可提）

> 批量化建议：写一个 `tools/fill_costs.py`，按 kind 扫 `WeaponShopData.lua` / `ResourceData.lua` / `MetaUpgradeData.lua`，
> 自动生成 data/*.json 的覆盖条目（含行号），一轮能清掉大部分。
