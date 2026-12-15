# -*- coding: utf-8 -*-
"""追加第 30 轮记录到 KB_METHODOLOGY.md（先备份）。"""
import os, io, sys, shutil, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DOC = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\KB_METHODOLOGY.md'
ts = time.strftime('%Y%m%d-%H%M%S')
bak = DOC + f'.bak30-{ts}'
shutil.copy2(DOC, bak)
print('[BAK]', bak, os.path.getsize(bak), 'bytes')

SECTION = """

---

## 2026-11-27 05:52 巡检（第 30 轮）：从逐条人工转成按类批量，库缺 178 → 45

### 一、这轮换了打法

第 29 轮是「一条一条查源码」，13 条花了两小时。可剩下的 `库内条目缺数值` 还有 178 条 ——
按上次节奏要十几轮。这轮改成**按类别批量提取**，先看缺口分布：

| kind | 条数 | 数值从哪来 |
|---|---|---|
| hades2 世界升级 | 55 | `WorldUpgradeData.lua` 每条的 `Cost = { 材料 = 数量 }` |
| hades2 武器/形态商店 | 49 | `WeaponShopData.lua` 每条的 `Cost` |
| hades2 资源 | 39 | 数值不在脚本侧，但有获取途径（`<id>_Details` 文本） |
| hades2 赏金 | 35 | `BountyData.lua` 的 `DifficultyRating` / 规定武器 / 固定奖励 |

四类都能机器提取，于是写了三个一次性工具留在 `tools/`。

### 二、三个新工具

| 工具 | 作用 | 本轮产出 |
|---|---|---|
| `tools/fill_costs.py` | 解析 `WorldUpgradeData.lua` / `WeaponShopData.lua` 的 `Cost` 表（按 `\\tName =` 切块 + 大括号配对取表体），生成覆盖条目 | **97 条**（55 世界升级 + 42 形态） |
| `tools/fill_resources.py` | 从 `ResourceData.IconPath` 判类别（Ore/Plant/Boss/Other），从 `<id>_Details` 取获取途径；`{$Keywords.X}` 变量查 zh-CN 换真实中文名 | **45 条**（含 7 条 kind 错标的资源） |
| `tools/fill_bounties.py` | 解析 `BountyData.lua` 的试炼包：难度评级、规定武器（含形态）、信物、固定奖励、`MaxGodsPerRun` 等限制 | **33 条** |

结果：`库内条目缺数值` **178 → 45**（一次清掉 133 条），`--full` 缺口合计 56 → 56 中库缺只占 45。

### 三、三个坑（都是「跑第二次才暴露」的）

| 坑 | 现象 | 修法 |
|---|---|---|
| 脚本不幂等 | 第二次跑时 `r['description']` 已是自己上次写的，于是「用途：月尘（…）获取途径：… 用途：…」套娃 | 先判断正文含「获取途径：」，若是则 `rsplit('用途：',1)[-1]` 只取末段用途 |
| 库里 kind 错标 | `PlantIShaderot` / `OreOIron` / `MixerHBoss` / `OreQScales` / `PlantIPoppy` / `OrePAdamant` / `OreChaosProtoplasm` 这 7 个**资源**在库内 kind 是「武器/形态商店」——因为它们只在 `WeaponShopData` 的 `Cost` 里出现过，被自动抽取当成了商品 | 生成条目的 kind 强制写 `资源`；筛选条件加 `or id in res_meta`（ResourceData 有 IconPath 就算资源） |
| 中文名不在一个文件里 | 武器/信物/奖励来源的中文名在 `TraitText` / `ScreenText`，只查 `HelpText` 全是英文 ID | `disp()` 建跨文件索引（HelpText / ScreenText / TraitText / MacroText / MiscText），取名最短的一条 |

顺带两个老坑复现：**PowerShell 不支持 `python - <<EOF` heredoc**（三次踩中，一律改成写文件再 `scp`）；
**`Select-Object -First N` 会提前掐断管道**，让 ssh 报 `exit code: 1`，不是命令失败。

### 四、剩下 45 条为什么不再补

全是**资源**（月尘、骨灰、蜜露、各类种子/矿石/炼金材料）。它们的获取途径已经写清：

```
▸ 获取：用月牙镐在色萨利裂谷开采矿藏获得
▸ 用途：主要用于涉及勇气与信心的咒语。
▸ 游戏内文案：这种金属虽然沉重而易生锈，但胜在可塑，因此仍然颇受珍视。
```

但**数量/概率确实不在脚本侧** —— `ResourceData.lua` 每条只有 `IconPath` / `TooltipId` / 拾取语音，
掉落量在引擎权重表里。条目里已经明写「掉落量与概率不在脚本侧（引擎权重决定）」，
所以 `scan_gaps.py` 仍会把它们算作「通篇无数字」。

**这是预期的**，不去改检测器加白名单 —— 白名单一旦开了口子，真缺口也会被顺手塞进去。

另外 2 条「赏金」列表项（`RewardStoreOverrides` / `RandomMetaUpgradeCostTotal`）查明**不是试炼**，
而是赏金包里的字段：前者是「覆盖该试炼商店卖什么」（BountyData 里出现 13 处），
后者是「随机虚空升级预算 = 30」（`BountyLogic.lua:681,701`）。已写说明条目，避免下次再被当试炼追问。

### 五、验证

```
A) merge_faq：25 个数据文件，hades1 247 / hades2 562                                  ✅
B) scan_gaps --full：库缺 178 → 45（清 133 条）                                        ✅
C) lookup 抽查 8 条：月尘/铁矿/泪珠/清洁泉水/命定干预/潘形态/原初试炼/海盐试炼          全部命中且数值正确 ✅
D) 8137 重启：/health 200；kb.out「混合检索已就绪 1.4s（FTS5 + bge-m3 向量，RRF 1:2）」 ✅
```

### 六、教训

> **同一种缺口出现 20 次以上，就别再一条一条修了 —— 先看它有没有共同的表结构。**
> 178 条缺口里 133 条来自三张表（`Cost` / `Details` / `BountyPackage`），
> 写三个解析器比写 133 条 data 快两个数量级，而且不会抄错行号。

> **批量脚本第一次跑对不算对，第二次跑还是对的才算对。**
> 三个工具的第一次输出都「看着挺好」，第二次跑才暴露套娃、kind 错标、中文名缺失。
> 幂等性要在「写完立刻再跑一遍」时验，不能等到下一轮。

> **自动抽取会把「成本里的材料」和「商品」混成一个 kind。**
> 7 个资源因为只在 `WeaponShopData` 的 `Cost` 里出现，被当成了「武器/形态商店」。
> 判类别要回到**定义处**（`ResourceData` 有没有这条），不能看它被谁引用。
"""

with open(DOC, 'a', encoding='utf-8') as f:
    f.write(SECTION)
print('[OK] 追加完成，新大小', os.path.getsize(DOC), 'bytes')
