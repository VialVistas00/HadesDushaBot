# -*- coding: utf-8 -*-
"""追加本轮巡检记录到 KB_METHODOLOGY.md（先备份）。"""
import os, io, sys, shutil, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DOC = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\KB_METHODOLOGY.md'
ts = time.strftime('%Y%m%d-%H%M%S')
bak = DOC + f'.bak29-{ts}'
shutil.copy2(DOC, bak)
print('[BAK]', bak, os.path.getsize(bak), 'bytes')

SECTION = """

---

## 2026-11-27 05:00 巡检（第 29 轮）：库缺 10 条 + 全量复查揪出 3 个重复推脱 + 盾编号质疑归档

### 一、本轮规模

| 口径 | 结果 |
|---|---|
| 增量（04:52 之后） | 推脱 0 / 质疑 0 / 未命中 0 / **库内条目缺数值 10**（报只带前 10，实际 188） |
| 顺手跑的 `--full` | 重复推脱 **3**、回答推脱 26（硬 17）、用户质疑 2、未命中 15、库缺 188 |
| 人格信号 | 正常（5/10 带杜莎语气） |

增量是干净的，但 `--full` 把历史积压摊开了。按优先级先做①（重复推脱 ≥2 次）和②（用户质疑），再做⑤（库缺前 10 条）。

### 二、改了什么

| # | 类型 | 对象 | 处理 |
|---|---|---|---|
| 1 | ⑤ 库缺 | hades1 `BossDifficultyShrineUpgrade`「极端措施」 | 补 4 级热度 1/2/3/4、每级 +1 个 Boss、第 4 级需 HadesEMFight、解锁对话行号 |
| 2 | ⑤ 库缺 | hades1 `HarpyDifficultyShrineUpgrade` | 补 2 级各 1 热度；**并写明 `Skip = true` 且全脚本零引用 → 遗留未启用，游戏里不出现** |
| 3 | ⑤ 库缺 | hades1 `NoInvulnerabilityShrineUpgrade`「个人责任」 | 补 1 级 1 热度、受伤无敌 -100%、需 HardMode、ShrineUpgradeOrder 第 16 项 |
| 4 | ⑤ 库缺 | hades2 四个形态（喀耳刻/摩墨斯/阿努比斯/阿尔忒弥斯） | 补真实 Cost：莲花5+大理石5 / 珍珠1+石灰岩3 / 尖牙2+泪珠5 / 曜石1+银矿15，附材料中文名行号 |
| 5 | ⑤ 库缺 | hades2 三资源（珍珠/尖牙/曜石） | 补获取途径（俄刻阿诺斯 Boss 掉落 / 奥林匹斯山顶采集 / 哀悼原野镐矿）；**并纠错：原条目的「房间不能是 H_Bridge01」是拾取语音条件，不是获取方式** |
| 6 | ① 重复推脱 | `TemporaryBoonRarityTrait`（阿里阿德涅的纱线） | 重写 answer：RarityBonus 是**掷骰加值**不是提档；稀有 +100 点、史诗 +25、传说 +10；基础值 10/5/12/0；折算 ≈ 传说 22 / 史诗 23 / 稀有 55 |
| 7 | ① 重复推脱 | `SuperTemporaryBoonRarityTrait`（欧律狄刻 BuffFutureRarity） | 新建：`AddSuperRarityBoost` 只挂 trait，**不经过 GetUpgradedRarity**；3 次 |
| 8 | ① 重复推脱 | `h1_cerberus_treat`（第四层狗粮） | **推翻上一轮结论**：狗粮 = `CerberusKey`，固定在 `D_Reprieve01` 生成，概率 `1 ÷ (5 − 已完成翼数)` |
| 9 | ② 质疑 | 盾2/盾3 写反 | 24 个形态全量核对，**库内与源码 0 差异**；错在 11-26 10:09 那次回答，条目本身已正确 |
| 10 | 工具 | `tools/merge_faq.py` | 透传 description/steps/flat/sources/tier；`flat` 归一为 list |

### 三、关键发现 1：merge_faq.py 会给 scan_gaps.py 埋雷

`merge_faq.py` 原来写 `"flat": True`（bool）。而 `scan_gaps.py` 第 231 行是
`" ".join(r.get("flat") or [])` —— 对 `True` 会抛 `TypeError: can only join an iterable`。

之前没炸，是因为 merge 写进去的 kind 全是 `MANAGED_KINDS`（社区常识/好感事件/…），
不在 `NUMERIC_KINDS`（武器/形态商店、虚空之镜升级、资源、赏金、世界升级）里，scan 不碰。

本轮我把「虚空之镜升级 / 资源 / 武器形态商店」的覆盖条目也交给 merge，
一旦照旧写 `flat: True`，下一轮扫描直接崩。所以先改 merge：`flat` 一律 `_as_list()`，
同时把 `description / steps / sources / tier / weapon` 一起透传 —— 否则用 data 覆盖库内条目时，
原有的正文和出处会被清空（只留 answer），等于把 rich 条目洗成空壳。

### 四、关键发现 2：狗粮规律是查得到的 —— 上一轮「查不到」是关键词选错

上一轮（第 28 轮）写的结论是：

> `LootData` / `RoomData` / `EncounterData` / `Interactables` 全无喂狗相关 →
> 「出现规律不是脚本资源里定义的东西」

本轮从**触发者**倒着推，一次就通了：

```
NPCData.lua:6257  CerberusBossDoorUnlock01 → UnlockDoor(DoorId = 547460)
                  RequiredRoomThisRun = "D_Reprieve01"
RoomDataStyx.lua:592  D_Reprieve01（InheritFrom BaseStyxWingEnd + BaseStyx）
                  616-631  StartUnthreadedEvents → SpawnConsumables{ ConsumableName = "CerberusKey" }
                  598      ForceChanceByRemainingWings = true
RunManager.lua:641-646  chance = 1 / (5 - CompletedStyxWings)
```

所以「规律」是：**每到翼末掷一次骰，概率 1/(5−已完成翼数)** → 20% / 25% / 33.3% / 50% / 100%。
走满 5 个翼，最后一个翼末必出。房间门槛 `RequiredMinBiomeDepth = 7`、`RequiredMinWingDepth = 3`。

教训不是「我搜得不够多」，而是**搜的方向错了**：按物品名（Food/Snack/Treat）搜掉落表，
而它压根不是掉落物，是房间事件里的 `SpawnConsumables`。正确入口是先找到「谁在用它」——
门 ID 出现在 NPCData 的开门逻辑里，顺着房间名就能落到 RoomDataStyx。

### 五、关键发现 3：纱线被两套错误说法轮流污染

库里曾有两条互相矛盾、且都错的条目：

| 条目 | 说法 | 错在哪 |
|---|---|---|
| `sys_yarn_rarity_boost` | RarityBonus 读成「当前档→下一档的概率」：普通→稀有 100%、稀有→史诗 25%、史诗→英雄 10% | `RareBonus` 是「该祝福出场时落在稀有档的掷骰值」，与当前档位无关；`LegendaryBonus` 对应传说档，不是英雄档 |
| `val_yarn_final` | 「纱线不是加概率，是直接提一档」，走 `AddSuperRarityBoost → GetUpgradedRarity` | 完全反了。`AddSuperRarityBoost` 的唯一调用点是欧律狄刻的 `EurydiceBuff`；它挂的 `SuperTemporaryBoonRarityTrait` 本身也是 **RarityBonus 型**；`GetUpgradedRarity` 根本不在那条路径上 |

正确链条（本轮核对）：

```
TraitData.lua:20089   RarityBonus = { RareBonus = 1, EpicBonus = 0.25, LegendaryBonus = 0.1 }
RoomManager.lua:2748  rareRoll += 1 / epicRoll += 0.25 / legendaryRoll += 0.1
TraitScripts.lua:1680 按 Legendary → Heroic → Epic → Rare 依次 RandomChance
Random.lua:143        RandomChance = rng:Random() <= chance（≥1 必中）
```

`s = Val` 已合并进 `sys_yarn_rarity_boost`，`val_yarn_final` 已从 data 删除，避免两条并存再被随机命中。

### 六、盾2/盾3 质疑：24 个形态全量核对，0 差异

用户 11-27 00:58 说「盾3盾2写反了」。按「一个错就全量核」的原则，
把 `WeaponUpgradeData.lua` 六把武器的数组顺序 + `HelpText.zh-CN` 的 DisplayName 全拉出来，与库内对照表逐条比对：

```
剑1 剑2 剑3 剑4 / 矛1 矛2 矛3 矛4 / 盾1 盾2 盾3 盾4 /
弓1 弓2 弓3 弓4 / 拳1 拳2 拳3 拳4 / 炮1 炮2 炮3 炮4
差异数: 0
```

盾2 = 卡俄斯形态（`ShieldRushBonusProjectileTrait`，数组第 2 项）、
盾3 = 宙斯形态（`ShieldTwoShieldTrait`，数组第 3 项）—— **库内没错，源码也没错**。

真正错的是 11-26 10:09 那条发出的话：「宙斯形态是盾2；混沌形态才是盾3」。
那条已经在 21:13 的 shieldfix 里随条目修正，但模型仍可能复述。两个条目里已带「易混提示」与源码行号，
本轮再把 `aspect_shield2/3` 的 answer 复核一遍，确认口径一致。

### 七、验证

```
A) merge_faq.py：合并 21 个数据文件，清理 94 条，hades1 247 / hades2 562            ✅
B) recipe_lookup 终验 20 问法（3 重复推脱 + 2 盾 + 10 库缺 + 5 别名）  20/20          ✅
C) 24 形态全量核对                                                        0 差异      ✅
D) scan_gaps.py --full：库缺 188 → 178（本轮 10 条全部出清）                          ✅
E) 8137 重启：/health 200；kb.out「混合检索已就绪 1.4s（FTS5 + bge-m3 向量，RRF 1:2）」✅
F) /api/presets 含 hades-qa；config.json agentPreset = hades-qa                       ✅
```

> 人格信号附注：新 bridge.log（04:58 起）里只有两条 **历史** 警告
> `preset "qq-chat" 不在 DSH 可用清单（… hades-qa）中`（04:40 / 04:50，改配置前的），
> 04:58 重启后无新告警；且日志里没有「已挂载 preset hades-qa」这句字样，属该版本日志文案差异，不是缺失。
> 按规则只做检查、不改人格。

### 八、教训

> **「我没查到」不等于「查不到」，别把前者写成结论固化进库。**
> 上一轮把「扫过 LootData/RoomData/EncounterData 都没有」写成了「这东西不是脚本定义的」，
> 结果下一轮就从 RoomDataStyx 里翻出精确到百分比的出现概率。查不到时，
> 更该写的是「我按什么关键词、扫了哪些文件」，而不是「这不存在」。

> **关键词决定视野。** 搜「狗粮」永远搜不到 `CerberusKey`；
> 换成搜「谁在用它」（门 ID / 房间名）一步就到位。
> 排查顺序应该是：**使用者 → 生成处 → 概率规则**，而不是从物品名硬猜。

> **同名概念要盯住「字段落在哪条路径上」。**
> `RarityBonus`（掷骰加值）和 `GetUpgradedRarity`（档位 +1）是两个系统，
> 因为都跟「稀有度」有关，就被先后两次混成一条。判别方法只有一个：
> **跟到实际消费点**（这里就是 `GetRarityChances` 和 `TraitScripts:1680`），不能看到相关字段就当结论。

> **改数据格式的脚本，先想下游谁会读。**
> `merge_faq` 写 `flat: True`，`scan_gaps` 却 `" ".join(flat)` —— 只是刚好没撞上。
> 本轮如果不先修 merge，下一轮扫描直接抛 TypeError，整条巡检链就断了。
"""

with open(DOC, 'a', encoding='utf-8') as f:
    f.write(SECTION)

print('[OK] 追加完成，新大小', os.path.getsize(DOC), 'bytes')
