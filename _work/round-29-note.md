
---

## 十八、2026-11-27 11:45 全量重查历史对话（用户指令）

> 不是定时巡检，是用户直接要求「重新查一遍历史对话」。所以这次**不用词表**，
> 把库里所有对话全量拉出来重新过一遍。

### 一、数据源与规模

日志已轮转，历史在 `.1` 备份里：

| 文件 | 行数 | 说明 |
|---|---|---|
| `tool-calls.jsonl.1` + `tool-calls.jsonl` | 2001 + 72 | bot 全部工具调用 |
| `qq-activity.log.1` + `qq-activity.log` | 501 + 166 | 全部群消息 |
| `bridge.log.1` + `bridge.log` | 2001 + 597 | 桥接日志 |

**统计结果**：
- bot 发出消息 **144 条**（去重后仍 144，无重复）
- 用户消息 **538 条**
- 时间跨度 11-26 14:04 → 11-27 11:42（本地）

### 二、最重要的发现：自动挖掘的脏数据在抢答案

`data/mined.json`（11:42 由 `hades_mine` 工具生成）有 7 条 `kind="深挖结论"` 的条目，
内容是**关键词附近字段的机械摘录**：

| 用户问题（= 条目 title） | 条目给的「答案」 |
|---|---|
| 杖1特攻打特效还是物理 | `WeaponStaffSwing Value=400`、`Duration=0.1；Speed=300` |
| 蜜露 GiftDrop 出现条件 | `ChamberGoldTrait BaseValue=10`、`ChamberStackTrait Multiplier=1.00` |
| 水仙花平原岩浆伤害 | `Damage（TraitData.lua:1）` ← 行号 :1 明显是错的 |
| 扎格列欧斯房间出现概率 | `RoomRewardHealDrop Value=1.0` 等 |

**全部答非所问，还带「（自动挖掘，待人工复核）」字样、`source` 为 `None`。**

危害是实测出来的：

```
修复前 lookkup("杖1特攻打特效还是物理")
  → mined_1795726847  ← 抢走了
  → bot 会输出「（自动挖掘，待人工复核）+ 一堆无关字段」

修复后
  → h2_staff_special  ← 人工做对的条目
  → 「Hades II 的数据层没有『物理伤害 vs 魔法/特效伤害』这个分类字段」
```

**为什么会抢**：mined 条目的 `title` 就是用户原话，在别名阶段精确命中，优先级高于后续匹配。

**处置**：
1. `data/mined.json` → 移到 `data/_unverified/`（不删，静置待人工复核；merge 只扫 `data/*.json`，子目录不参与）
2. 从 `recipe_lib.json` 精确删除 7 条 `mined_*`（**因为 `kind="深挖结论"` 不在 `MANAGED_KINDS` 里，光移文件清不掉**）
3. 给 `merge_faq.py` 加清理规则：每次 merge 先删 `id` 以 `mined_` 开头的条目

### 三、补了一个真缺口：双重祝福的前置怎么查

历史里 bot 在 15:44 说过「每对双神的前置库里没有成表，我给不了清单」——
**这句是错的**。数据就在 `TraitData.lua` 的 `TraitRequirements` 表（:121 起）：

```lua
WeakPotencyBoon = { OneOf = LinkedTraitData.AphroditeWeakTraits },      -- 任选一

LightningVulnerabilityBoon =                                            -- 双神：每组各取一个
{
    OneFromEachSet =
    {
        LinkedTraitData.PoseidonKnockbackAmplifyTraits,   -- 波塞冬组
        { "ZeusWeaponBoon", "ZeusSpecialBoon", },          -- 宙斯组
    },
}
```

- `TraitData.lua` 里共 **46 个** `OneFromEachSet`，跨神的即双神祝福
- `TraitData_Talent.lua` 另有 **9 个** `IsDuoBoon`（月咒系双神天赋）
- 常用前置组定义在 `LinkedTraitData`（:104-119），可直接引用

新条目 `h2_duo_prereq`，答案里写明「更正一条旧说法」。

### 四、宽口径复查的其他结果

**用户消息命中质疑词 6 条，其中 4 条是误报**：
```
[22:46:56] 你重新开个档                <- "重新"（不是质疑）
[23:45:26] 他会每小时把答了答不上来的问题重新写逻辑  <- "重新"（是夸）
[09:49:34] 哦我 api 设置错了           <- "错了"（用户在说自己）
[11:42:39] 这种玩意你问哪个ai都没有啊   <- "没有啊"（吐槽其他 AI）
```
真正的质疑仍然只有 `[00:58:38] 盾3盾2写反了`（已处理）。

**「黑弓」确实库里没有**：hades1 全库 grep 只命中一条 Artemis 台词
（`Artemis_0202`，讲的是「我的狮鹫箭头」），没有任何弓叫「黑弓」。
bot 当初的反问是合理的。

**35 条宽口径推脱的分类**：
- 真可补：双重祝福前置 ✅ 本轮补了
- 已能答（历史遗留）：矛2解锁、卡戎好感、纱线×5、爱神特攻、强弓手、杖1特攻/攻击、狗粮
- 合理推脱：配装/热度点法/玩家偏好/三代消息/以撒（别的游戏）/墨利诺厄年龄/版本改动史

### 五、另一个发现：data 目录有别的进程在写

05:03–11:42 之间新增 10 个数据文件（约 197 条），不是我建的：

```
mined.json(7)  gap34_nectar.json(1)  fill30_fixmeta.json(2)
fill30_resources.json(45)  fill30_bounties.json(33)  fill30_costs.json(97)
gap29_dup_answers.json(1)  fix_20261127_yarn.json(1)
gap29_hades2_aspects.json(7)  gap29_hades1_contracts.json(3)
```

抽查质量：`fill30_*`、`gap29_*`、`gap34_*` 的 `answer` 字段为空，但 **有 `description` + `flat`**，
`format_recipe` 会正常输出（实测「命定干预」263 字、「喀耳刻形态」739 字、「极端措施」889 字）。
**全库 0 条真正空条目** —— 我一开始只看 `answer` 就以为数据坏了，这是误判。

### 六、验证

```
A) 隔离+删除后：杖1特攻打特效还是物理 -> h2_staff_special（不再被抢） ✅
B) 输出含正确结论，不再含「自动挖掘，待人工复核」                      ✅
C) h2_duo_prereq × 6 种问法                                          ✅
D) merge 规则已加：每次自动清 mined_*                                ✅
E) 回归 5 项（杖1特攻/双重祝福前置/盾2/杖1攻击/狗粮）                  ✅
F) 服务重启，四任务 Running                                          ✅
```

### 七、教训

> **自动生成的条目必须有人复核门禁，不能直接进可检索库。**
> `mined_*` 自己都写了「待人工复核」，但它已经能被 `lookup` 命中、能进 answer ——
> 等于「贴着草稿标签的成品」。这类数据应该躺在待审区，而不是主库。

> **「只看一个字段」这个错，我一天犯了两次。**
> 03:00 轮我只看 `WeaponData_Staff.lua` 找不到伤害就说「取不到」（其实在 sPlayerProjectiles.sjson）；
> 这轮我只看 `answer` 为空就说「197 条数据是空的」（其实 `description`+`flat` 都有内容）。
> **判断一条数据有没有内容，要看它的完整展示路径，不是看某个单独字段。**

> **`MANAGED_KINDS` 这种白名单，新增 kind 时要同步。**
> `kind="深挖结论"` 不在名单里 → merge 永远清不掉它 → 移走源文件也没用，
> 必须直接改运行库。白名单维护是长期成本。

> **用户说「重新查一遍」，往往意味着「别用你原来那套筛子」。**
> 这次不用词表、全量拉 144 条回复 + 538 条消息，才看到 mined 抢答案这种
> 词表永远抓不到的问题（它输出的文字里没有推脱词，看起来很正常）。
