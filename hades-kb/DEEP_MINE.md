# hades_mine · 深度挖掘

> 2026-11-27 ｜ 让 bot 在「查不到」的时候自己去源码里挖到底

---

## 一、它解决什么问题

之前 agent 手上有 `hades_search` / `hades_recipe` / `hades_dialog` / `hades_source`，但**每个只查一次**。
查到一半没结果，它就倾向收工说「不知道」——靠 prompt 写「不许放弃」是不可靠的，模型该偷懒还是会偷懒。

`hades_mine` 把「挖到底」变成**一次原子调用**：进来一个问题，出去一份带文件行号的证据链，中间没有放弃的出口。

```
问题
 ├─ 混合检索（FTS5 + bge-m3）        → 文本证据 + 候选 Id
 ├─ 武器/技能推导                     → 「杖1特攻」→ WeaponStaffSpecial
 ├─ 读 Lua 源码块                     → 定义 + 字段
 ├─ 顺 InheritFrom 追父表（≤3 层）
 ├─ 顺字符串引用多跳（≤2 跳）          → TraitName = "XxxTrait"
 ├─ 抽数值字段                        → Damage / RarityBonus / Cost / Multiplier…
 └─ 落库 data/mined.json（下次直接命中）
```

---

## 二、实测效果（VM 上跑）

**能挖到的**

```powershell
hades_mine("阿里阿德涅的纱线提升多少", game="hades1")   # 722 ms
→ TemporaryBoonRarityTrait（TraitData.lua:20083）：
  RarityBonus={RareBonus=1, EpicBonus=0.25, LegendaryBonus=0.1}；Cost=70
```

这个问题在群里被问了三次、bot 三次答「资料库里没写数值、给不出」。真答案一行代码就在那里。

```powershell
hades_mine("火炬特技吃不吃攻速", game="hades2")        # 5835 ms
→ TorchSpecialDurationAspect（TraitData_Aspect.lua:2396）：Multiplier=0；BaseValue=0.04
  WeaponTorch（CodexData.lua:25）：Value=400
  TorchAttackSpeedTrait（TraitData_Torch.lua:711）：Multiplier=1；BaseValue=0.8
```

**还不够准的**

```powershell
hades_mine("杖1特攻打特效还是物理", game="hades2")      # 只给到 WeaponStaffSwing（普攻）
```

原因：Hades 里没有「特效/物理」这种分类，而且 Hades II 杖的特攻在源码里叫 `WeaponStaffBall`，
不是 `WeaponStaffSpecial`。这类**玩家自造的分类词**目前只能挖到邻近的定义，给不出「是/不是」。

---

## 三、三个关键设计（踩过才知道）

### 1. 检索回来的 Id 多半不是 Lua 标识符

`hades_search` 返回的 `Attack3`、`SpecialSet` 是**文本条目 Id**，拿去 `find_ident` 必然落空。
所以加了 `WEAPON_TERMS` / `SKILL_TERMS` 两层映射，从口语直接推出 `WeaponStaff`、`StaffSpecial` 这种。

### 2. Hades II 的武器名带后缀

不是 `WeaponStaff`，是 `WeaponStaffSwing` / `WeaponStaffSwing2`。精确匹配永远落空，
所以 `find_prefix` 兜底做前缀匹配。

顺序有讲究：**先试组合名（WeaponStaffSpecial）再试纯武器名（WeaponStaff）**，
否则一前缀匹配就撞上 `Swing`，问特攻答普攻。

### 3. 多跳靠字符串引用，不是继承

纱线那条链是这样的：

```
TemporaryBoonRarityTrait   RarityBonus = {...}     ← 真正的数值在这里
AddSuperRarityBoost        函数体里：TraitName = "SuperTemporaryBoonRarityTrait"  ← 顺着这条字符串才能下去
superTemporaryBoonRarityTrait  RemainingUses = 3
```

只追 `InheritFrom` 会漏掉这条。`string_refs()` 专门抓块里的 `"XxxTrait"` 字符串字面量。

---

## 四、输出结构

```
【深挖：<问题>】
耗时 N ms｜hades1

== 结论（都可追到文件和行号）==
· <字段>=<值>（文件:行号）

== 证据 ==
[Id] hades1 Scripts/Xxx.lua:123
    原文摘要

== 挖过哪里 ==
· 混合检索：命中 N 条文本证据
· 武器/技能推导：WeaponStaff、StaffSpecial
· 候选标识符：…
· 源码：检查了 N 个文件，追了 M 个标识符、最多 2 跳
```

**即使挖空，「挖过哪里」也是完整的**——agent 必须把它讲出来（查过哪些文件、追到哪层、还差什么），
而不是回一句「查不到」。这是「不再答不出来」的真正含义：答不出来也要给出**可核验的尽力痕迹**。

---

## 五、落库

挖到结论时写 `data/mined.json`，格式与 `data/*.json` 一致：

```json
{"_readme": "...", "entries": [{"id": "mined_...", "kind": "深挖结论",
  "aliases": [...], "answer": "（自动挖掘，待人工复核）...", "auto": true}]}
```

上限 200 条，超过丢最老的；同一问题重挖会替换旧条目。

由每小时的巡检跑 `merge_faq.py` 时一起吸收进 `recipe_lib.json`。
自动条目带 `auto: true`，人工复核时一眼能分出来。

---

## 六、边界（别指望它做到的事）

| 做不到 | 为什么 |
|---|---|
| 版本改动历史（"以前是不是这样"） | 游戏源码只反映当前版本，历史不在里面 |
| 社区攻略、手感、配装推荐 | 不是游戏数据，源码里没有 |
| 玩家自造分类（"特效/物理"） | 游戏里没有这个维度，挖到的是邻近定义 |
| 跨文件的数据流（伤害走哪条管线） | 需要真正的执行流分析，目前只做静态引用 |
| **机制解释（"为什么 X 会 Y"）** | **它会挖到无关数值，而且看起来很像答案** |

最后一条要特别小心。实测：

```
问：Boss房间为什么不能召唤伴偶
挖到：RoomRewardHealDrop（ConsumableData.lua:107）：Value=1.0
```

这条**跟问题毫无关系**，但格式完整、带文件行号，agent 很可能直接拿去组织答案。

原因：这类问题里都有游戏名词（「伴偶」「房间」），名字索引和检索都会命中一堆条目，
其中只要有一个带数值，就会被当成结论端上来。

**所以 mine 的定位是「挖数值」，不是「解释机制」。**
机制类问题应该走 `hades_search` / `hades_dialog`，persona 里的顺序也是 recipe → search → mine。
mine 是最后兜底，不是首选。

评估集里没有这类题（L2 数值 / L5 解锁 / L4 陷阱），所以 86.4% 这个数字**不覆盖**机制解释能力。

---

## 七、文件

| 文件 | 作用 |
|---|---|
| `hades-kb/tools/mine.py` | 实现（约 480 行） |
| `hades-kb/tools/hades_kb_mcp.py` | 注册为 MCP 工具 `hades_mine`（9 个工具之一） |
| `hades-kb/data/mined.json` | 自动落库（首次调用时创建） |
| `hades-kb/data/fix_20261127_yarn.json` | 人工复核过的纱线条目（含勘误） |
