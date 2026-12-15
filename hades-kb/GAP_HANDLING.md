# 「答不上来」的六种类型与应对

统计来源：Bot 实际回答 + 知识库结构分析。
每条都给出**根因**、**已在代码/数据层面做的修复**、**模型应该怎么答**。

---

## 一句话总结

之前的回答模式是：

> 「资料库里没有完整条目，我只查到个 XXX 标记，不敢打包票。」

问题不在「诚实」，在于**查到的东西没消化就交出去了**。

资料库里其实有 `flat` 条件链（732 条都有），只是里面混着 `RequiredFalseTextLinesThisRoom: xxx`
这种原始 SJSON 字段名，模型看不懂，就以为「没有」。

---

## 六种类型

### 类型 1：条件链有，但字段名看不懂

**症状**
```
▸ RequiredFalseTextLinesThisRoom: HadesAboutOlympianReunionQuest01A
▸ RequiredSourceValueFalse: InPartnerConversation
```

**根因**
`gen_recipes.py` 直接输出了 `字段名: 值`，没做翻译。

**已修复**
`tools/translate_raw_fields.py` + `translate_batch2.py` + `final_polish.py`：
把 **236 处**原始字段名翻译成中文描述。

```
▸ 本房间必须【没听过】这些对话：HadesAboutOlympianReunionQuest01A
▸ 来源对象这个属性必须【为假】：InPartnerConversation
▸ 上一局到过这些房间中任意一个：B_Boss01、B_Boss02
```

**模型应答**
直接照着念。如果还见到 `RequiredXxx:` 形式的，用自己的话解释 + 保留原始值作为锚点。

---

### 类型 1.5：条件里全是对话 ID（最影响体验）

**症状**
```
▸ 必须听过这些对话
   · 「AchillesRevealsGuanYuAspect01」
```

玩家完全不知道这是什么。

**根因**
解锁条件天然引用对话 Event 名，但模型没能力把它翻译成人话。

**已修复（2026-11-26）**
1. `tools/extract_dialogs.py` 从中文 sjson 提取 **4290 个对话 Event / 7384 条台词**
   → `index/dialogs.json`
2. MCP 新增 **`hades_dialog` 工具**，可按 Event 名 / NPC 名 / 台词内容查原话
3. `tools/humanize_recipes.py` 在每个对话 ID 后追加 NPC 原话摘要
4. 人格加硬性规则：涉及剧情/解锁来源必须调 `hades_dialog` 念原话

**现在的输出**
```
▸ 必须听过这些对话
   · 「AchillesRevealsGuanYuAspect01」（阿喀琉斯：小伙子，你可能也知道，
     我和你使用的武器还有点关系…）
```

**六个第四形态的揭示者与唤醒咒语（全部来自 game 文本）**

| 形态 | 揭示者 | 唤醒咒语 |
|---|---|---|
| 亚瑟（剑4） | 倪克斯 | 汝在石之监狱得到赦免 |
| 关羽（矛4） | 阿喀琉斯 | 我透过绯红凤凰的眼睛看着你 |
| 路西法（炮4） | 宙斯 | 我看到高傲的你从天堂跌落下来，落入了地狱的烈焰之中 |
| 罗摩（弓4） | 阿尔忒弥斯 | 我看到第七化身的手将你拉开 |
| 贝奥武夫（盾4） | 卡俄斯 | 我看到你傲然屹立在巨蛇的烈焰之中 |
| 吉尔伽美什（拳4） | **弥诺陶洛斯** | 我见到你征服了荒野，与死亡谈笑风生 |

> 注意：吉尔伽美什的揭示者是**弥诺陶洛斯（阿斯忒里俄斯）**，不是哈迪斯。
> 这是早期人工条目写错的地方，已修正。

---

### 类型 2：只有一行条件，没有上下文

**症状**
```
▸ 需要已解锁武器「墨利诺厄形态」（已解锁/已达成）
```

就这一行，没有说「墨利诺厄形态怎么解锁」。

**根因**
`gen_recipes.py` 只抽了当前条目的直接条件，没递归展开前置。

**模型应答**
先答这一条，再用 `hades_recipe` 查前置条目，**连续查 2 层**把链条补齐。

---

### 类型 3：标题是英文 ID

**症状**
```
【BaseStaffAspect2】· 武器/形态商店 · HADES2
```

**根因**
`WeaponShopData.lua` 里这些条目的 `Name` 字段是英文 ID，没对应的中文 DisplayName。

已清理掉纯字段名垃圾（3 条），但 185 条形态类条目仍是裸 ID。

**模型应答**
用 `hades_search` 按 ID 搜原文找 DisplayName。
搜不到就说清楚：「这是第 N 个形态，中文名资料库没收录」——别只说「查不到」。

---

### 类型 4：查到的是台词，不是机制

**症状**
查「灰飞烟灭」「虚空宝扇」能出结果，但全是对话台词。

实际数据：
- 「灰飞烟灭」命中 8 处，全是台词（Skelly_0003、Demeter_0025、Chronos_1077、Prometheus_0085…）
- 「虚空宝扇」「黑魂」在 **199 个 zh-CN 文本文件里零命中**

**根因**
玩家黑话 ≠ 游戏术语。游戏文本层根本没有这些词。

**已修复**
`data/community_faq.json` 写了 3 条，明确标注：
「这不是官方名」+「最可能指向什么」+「需要你补充语境」

**模型应答**
必须**明确区分台词和机制**，然后给最可能的指向，请对方补语境。

---

### 类型 5：来源在引擎层，不在脚本里

**症状**
「Hades 存档文件在哪里」——在 `Scripts/` 里搜 `save` 只能找到 `SaveProfile()` 调用，没有路径。

**根因**
存档路径由引擎（C#/XNA 层）决定，Lua 脚本里根本没有。

**已修复**
`data/community_faq.json` 写了精确路径，并注明：
「游戏 Lua 脚本里只有 SaveProfile() 调用，真正的读写路径由引擎决定」

**模型应答**
直接从常识答，但**标明来源性质**：「这是官方文档/社区通识，游戏内无文本记载」。

---

### 类型 6：真的没有

**症状**
扫遍所有相关文件都没有。

**模型应答**
不要说「资料库里没查到」就完了。要说**扫过的范围**：

> 「Hades I 的 Scripts 目录下没有相关定义；NPCData.lua 里的对话也没有提到这个。」

这比「查不到」有用得多 —— 对方知道你查到哪了。

**已知的真实缺口（源码被注释）**
`MailboxUnlocked`（信箱解锁）：`RequirementsData.lua:549` 附近的条件块
大部分被 `--[[ ... ]]` 注释掉了，无法给出精确触发点。这条如实说明。

---

## 已做的系统性修复

| 修复 | 工具 | 效果 |
|---|---|---|
| 翻译原始字段名 | `translate_raw_fields.py` | 229 处 |
| 翻译第二批 + 清垃圾 | `translate_batch2.py` | 6 处 + 删 3 条 |
| **提取全部对话** | `extract_dialogs.py` | **4290 Event / 7384 台词** |
| **新增对话查询工具** | `add_dialog_tool.py` | **`hades_dialog`** |
| **条件里补 NPC 原话** | `humanize_recipes.py` | **383 处** |
| **行尾 ID 补注** | `polish_tails.py` | **92 处** |
| 裸 ID 标题修正 | `fix_bare_titles.py` | 96 条 |
| 无中文名条目处理 | `fix_unnamed.py` | 86 条 |
| 形态揭示对话补充 | `enrich_aspects.py` | 6 个形态 |
| 展开深度 2→3 层 | `patch_depth.py` | 全库 |
| 武器旧名全量替换 | `final_polish.py` | 5 个旧名归零 |
| 人工补完整答案 | `data/*.json` 六个文件 | 46 条 |
| 别名匹配优化 | `patch_answer_priority.py` | 有 answer 的优先 |
| 人格加缺口处理规则 | `agent.cordis.yml` | 六类应对流程 |
| **人格加原话优先规则** | `agent.cordis.yml` | 禁止报代码名 |

### 完整重建流水线（10 步）

```powershell
$env:HADES_KB_DIR = "D:\hades-kb"
$py = "C:\Users\HPCT\tools\python\python.exe"

& $py D:\hades-kb\tools\extract_dialogs.py        # 1. 提取对话
& $py D:\hades-kb\tools\gen_recipes.py            # 2. 生成配方（3 层展开）
& $py D:\hades-kb\tools\clean_recipe_junk.py      # 3. 清垃圾
& $py D:\hades-kb\tools\fix_weapon_names.py       # 4. 修武器名
& $py D:\hades-kb\tools\translate_raw_fields.py   # 5. 翻译字段
& $py D:\hades-kb\tools\translate_batch2.py       # 6. 翻译第二批
& $py D:\hades-kb\tools\fix_bare_titles.py        # 7. 修裸 ID 标题
& $py D:\hades-kb\tools\fix_unnamed.py            # 8. 处理无中文名
& $py D:\hades-kb\tools\enrich_aspects.py         # 9. 形态揭示对话
& $py D:\hades-kb\tools\humanize_recipes.py       # 10. 说话人+原话摘要
& $py D:\hades-kb\tools\polish_tails.py           # 11. 行尾 ID
& $py D:\hades-kb\tools\final_polish.py           # 12. 武器名收尾
& $py D:\hades-kb\tools\merge_faq.py              # 13. 合并人工条目
```

> ⚠️ 必须设 `HADES_KB_DIR`，否则 `gen_recipes.py` 会去找本机硬编码路径。

---

## 人格里的规则（已同步进 agent.cordis.yml）

```
【查得不完整时怎么答（重要）】
资料库有时只给碎片，不要因此就说「资料库里没写明」然后放弃。

第 1 类：条件链有，但字段名看不懂 → 直接念中文描述
第 2 类：只有一行条件 → 再查 2 层前置
第 3 类：标题是英文 ID → 搜 DisplayName，搜不到说清是第几个形态
第 4 类：查到的是台词 → 明确区分台词和机制
第 5 类：来源在引擎层 → 直接答 + 注明来源性质
第 6 类：真的没有 → 说清扫过哪些文件

禁止的答法：
×「资料库里没有完整条目，我不瞎编」→ 然后什么都不给
×「我只查到个 XXX 标记」→ 然后停住
√ 给出查到的部分 + 明确说还缺什么 + 缺的那部分怎么继续查
```

---

## 当前覆盖统计

```
hades1: 218 条
hades2: 557 条

有完整人工答案：46 条（社区常识16 + 系统机制22 + 好感事件4 + 路线解锁4）
有可读条件链：732 条（字段名已翻译）
```

---

## 还能继续改的

1. **185 条裸 ID 标题** —— 需要从 `WeaponShopData.lua` 逐条解析 DisplayName
2. **类型 2 的递归展开** —— 让 `gen_recipes.py` 自动把前置条件展开到 3 层
3. **Hades I 的 NPC 剧情链** —— `NPCData.lua` 里 `RequiredTextLines` 的组合

前两项是工程问题，第三项是数据补全。
