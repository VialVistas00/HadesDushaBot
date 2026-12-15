# 知识库补全方法论

记录「怎么从游戏源文件里挖出一条完整触发链」，供后续扩充复用。

---

## 一、为什么要做这件事

机器人早期的回答经常是：

> 「资料库里没有像武器形态那样的完整条目，我只查到个 XxxLockedByYyy 的标记，
> 说明它跟某个东西绑定，但第几轮、要触发什么剧情，库里没写明，我不瞎编。」

这类回答**诚实但没用**。玩家要的是步骤，不是「我也不知道」。

根因：`gen_recipes.py` 只从「带 GameStateRequirements 的表」里抽条目，
**成体系的 NamedRequirements 条件组没被展开**。

---

## 二、源文件的地形图

### 关键文件（Hades II）

| 文件 | 作用 |
|---|---|
| `Scripts/RequirementsData.lua` | **条件组定义中心**。所有 `NamedRequirements` 在这里定义（3351 行，172 个条件组） |
| `Scripts/DeathLoopData.lua` | 房间/事件/门的触发条件（含所有 `GameStateRequirements`） |
| `Scripts/WorldUpgradeData.lua` | 坩埚咒语（升级）的定义、材料、前置 |
| `Scripts/PresentationBiomeQ.lua` | boss 战后的状态写入（如击败堤丰置位） |
| `Game/Text/zh-CN/HelpText.zh-CN.sjson` | 所有 UI 文本的官方中文名 |
| `Game/Text/zh-CN/_NPCData.zh-CN.sjson` | 所有对话台词 |

### 关键文件（Hades I）

| 文件 | 作用 |
|---|---|
| `Scripts/DeathLoopData.lua` | 好感事件、卧室场景、NPC 触发的条件 |
| `Scripts/WeaponUpgradeData.lua` | 武器形态定义（TraitName 顺序 = 形态序号） |
| `Scripts/NPCData.lua` | NPC 对话树与前置条件 |
| `Game/Text/zh-CN/HelpText.zh-CN.sjson` | 形态中文名、武器中文名 |

---

## 三、挖一条链的标准流程

### 第 1 步：找到「标记名」

从玩家的问题或机器人的回答里提取内部标识符，例如：

- `SurfaceRouteLockedByTyphonKill`
- `WorldUpgradeAltRunDoor`
- `MegaeraGift10`

### 第 2 步：全库定位

```python
# 扫 Scripts 目录，找哪些文件提到这个标记
for fn in os.listdir(SD):
    c = open(os.path.join(SD, fn), encoding="utf-8", errors="ignore").read()
    if TERM in c:
        print(fn)
```

重点看两类文件：
- **`RequirementsData.lua`** —— 这里通常有 `XXX = { ... }` 的**定义**
- **`DeathLoopData.lua` / `NPCData*.lua`** —— 这里是**引用**（`NamedRequirements = { "XXX" }`）

### 第 3 步：读定义，翻译条件

`RequirementsData.lua` 里的定义长这样：

```lua
SurfaceRouteLockedByTyphonKill =
{
    {
        PathTrue = { "GameState", "TyphonDefeatedWithStormStop" },
    },
    {
        PathFalse = { "GameState", "ReachedTrueEnding" },
    },
},
```

翻译规则：

| 字段 | 含义 |
|---|---|
| `PathTrue` | 这个路径必须为真 |
| `PathFalse` | 这个路径必须为假 |
| `Path` + `HasAll` | 路径指向的表里必须**全部**包含这些键 |
| `Path` + `HasAny` | 路径指向的表里**任意一个**存在即可 |
| `Comparison` + `Value` | 数值比较（`>=` / `<=` / `>` / `<`） |
| `NamedRequirements` | 引用另一个条件组（要递归展开） |
| `NamedRequirementsFalse` | 要求另一个条件组**不成立** |
| `FunctionName` | 需要看 Lua 函数实现 |
| `OrRequirements` | 里面任意一组成立即可 |

多个 `{ }` 之间是 **AND** 关系（全部满足）。

### 第 4 步：找「根条件」

顺着 `NamedRequirements` 递归，直到找到**玩家能操作的动作**：

- 买某个坩埚咒语 → 查 `WorldUpgradeData.lua` 的 `Cost`
- 听过某句对话 → 查 `NPCData*.lua` 这对话怎么触发
- 击败某个 boss → 查 `PresentationBiome*.lua` 里的置位函数

**这一步最关键。** 比如地表门的例子：

```
门 555784 需要 WorldUpgradeAltRunDoor
  → WorldUpgradeData.lua 里找到它叫「畅通无阻」
  → Cost = { PlantFMoly = 3, MixerFBoss = 1, MixerShadow = 1 }
  → GameStateRequirements = 听过 HecateAboutHermes01 或 HecateBossAboutHermes02
```

到这里，玩家能照着做了。

### 第 5 步：拿中文名

不要用自己翻译的名字。去 `HelpText.zh-CN.sjson` 里查官方名：

```python
txt = open("HelpText.zh-CN.sjson", encoding="utf-8").read()
i = txt.find('Id = "WorldUpgradeAltRunDoor"')
print(txt[i:i+300])   # DisplayName = "畅通无阻"
```

**这一步踩过坑**：之前 `recipe_lookup.py` 里手写的武器名（冥河之剑、埃癸斯之盾）
和游戏里的真实中文名（冥界之刃、混沌之盾）不一致，导致查不到。

### 第 6 步：写进 `data/*.json`

格式见下节。**必须写 `source` 字段，标行号。**

---

## 四、数据文件格式

放在 `hades-kb/data/` 下，任意数量，`merge_faq.py` 会自动合并。

```json
{
  "entries": [
    {
      "id": "route_surface_unlock",
      "title": "《Hades II》怎么解锁地表（奥林匹斯山）路线",
      "kind": "路线解锁",
      "game": "hades2",
      "aliases": ["地表路线怎么解锁", "怎么去地表", "奥林匹斯山怎么去", "地表门打不开"],
      "answer": "完整答案正文，可以多行，支持 Markdown 强调",
      "source": "raw/hades2/Scripts/WorldUpgradeData.lua 里 WorldUpgradeAltRunDoor 定义；DeathLoopData.lua:6919-6968"
    }
  ]
}
```

### 字段说明

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | ✅ | 唯一，建议 `类别_主题` 前缀（`route_` / `sys_` / `romance_` / `slang_` / `faq_`） |
| `title` | ✅ | 回答首行显示 |
| `kind` | ✅ | 分类。新增类别要同步加进 `merge_faq.py` 的 `MANAGED_KINDS` |
| `game` | ✅ | `hades1` / `hades2` / `both` |
| `aliases` | ✅ | 玩家可能的叫法，**越多越好**，匹配用 |
| `answer` | ✅ | 完整答案。有 `answer` 的条目优先于只有条件链的旧条目 |
| `source` | ✅ | 出处，**必须带文件名和行号** |

### 现有 kind

`社区常识` / `好感事件` / `路线解锁` / `系统机制`

---

## 五、合并与验证

```powershell
# 1. 合并所有 data/*.json 进库
python D:\hades-kb\tools\merge_faq.py

# 2. 测试查询
python D:\hades-kb\tools\recipe_lookup.py "地表路线怎么解锁"

# 3. 重启 DSH 让 MCP 重新加载
Stop-ScheduledTask -TaskName QqBridge,DshWeb
Start-ScheduledTask -TaskName DshWeb   # 等 45 秒
Start-ScheduledTask -TaskName QqBridge
```

**注意**：`merge_faq.py` 每次运行会先清空所有 `MANAGED_KINDS` 的条目再重新合并，
所以改 `data/*.json` 不会造成重复堆积。

---

## 六、已完成的覆盖

### Hades I（221 条）

| 类别 | 内容 |
|---|---|
| 武器形态（12 条） | 六把武器 × 4 形态，含正确的官方中文名 |
| 好感事件（4 条） | 墨盖拉 / 塔纳托斯 / 三者互斥 / 蜜酒机制 |
| 社区常识（11 条） | 盾4~炮4 黑话、存档路径、Steam 云同步、Xbox 存档 |
| 黑话（3 条） | 虚空宝扇、黑魂、灰飞烟灭 |
| 其他（191 条） | 商店、成就、虚空之镜、赠礼、消耗品 |

### Hades II（557 条）

| 类别 | 数量 | 内容 |
|---|---|---|
| 图鉴 | 127 | CodexData 全部条目 |
| 武器/形态商店 | 127 | 六把武器 × 各形态 |
| 世界升级 | 91 | 坩埚咒语 |
| 赏金 | 83 | BountyData |
| 赠礼/信物 | 52 | GiftData |
| 资源 | 47 | ResourceData |
| **系统机制** | **22** | 祭坛、炼金锅、混沌、换装店、信箱、命运三女神、赫卡忒离队、近真结局、敌手之誓4级、锤子、天赋、法术、**奥林匹斯神出场**、**野外NPC冷却**、**堆叠升级**、**奥德修斯流浪**、**好感冷却**、**调查点**、**涅墨西斯**、**混沌遭遇** |
| 成就 | 20 | AchievementData |
| 消耗品 | 20 | ConsumableData |
| **社区常识** | **16** | 黑话、存档路径、云同步 |
| 虚空之镜升级 | 13 | MetaUpgradeData |
| 武器形态 | 12 | 形态条目 |
| **好感事件** | **4** | 墨盖拉、塔纳托斯、互斥、蜜酒 |
| **路线解锁** | **4** | 地表路线、二次上锁、停息风暴、路线选择 |
| 使魔 | 3 | FamiliarData |
| 商店 | 1 | StoreData |

### 资源中文名对照（踩坑后必查）

| 内部 ID | 官方中文名 |
|---|---|
| `PlantFMoly` | 摩吕草 |
| `MixerFBoss` | 余烬 |
| `MixerGBoss` | 珍珠 |
| `MixerHBoss` | 泪珠 |
| `MixerIBoss` | 玄象砂 |
| `MixerOBoss` | 金苹果 |
| `MixerPBoss` | 羽毛 |
| `MixerQBoss` | 虚空之眼 |
| `MixerShadow` | 暗影 |

**写材料时不要自己猜，去 `HelpText.zh-CN.sjson` 按 ID 搜 `DisplayName`。**

---

## 七、还可以扩的方向

扫 `RequirementsData.lua` 的 172 个条件组，被引用次数最多的那些就是玩家最常撞到的：

| 条件组 | 引用数 | 是否已补 |
|---|---|---|
| `ReachedEpilogue` | 44 | ✅ |
| `BossDifficultyActive` | 36 | ✅ 敌手之誓 |
| `HecateMissing` | 29 | ✅ |
| `NearTrueEnding` | 12 | ✅ |
| `OlympianOnSpawnVoiceLinesAllowed` | 11 | ✅ 奥林匹斯神出场 |
| `SurfaceRouteLockedByTyphonKill` | 11 | ✅ |
| `ShrineUnlocked` | 8 | ✅ |
| `TrueFatesQuestCanBeCompleted` | 7 | ✅ |
| `TalentLegal` | 7 | ✅ |
| `NoRecentFieldNPCEncounter` | 7 | ✅ 野外NPC冷却 |
| `CosmeticsShopUnlocked` | 6 | ✅ |
| `NoRecentNemesisEncounter` | 6 | ✅ 涅墨西斯 |
| `StackUpgradeLegal` | 5 | ✅ |
| `HammerLootRequirements` | 5 | ✅ |
| `OdysseusWandering` | 5 | ✅ |
| `NoRecentBecomingCloserEvent` | 5 | ✅ |
| `MailboxUnlocked` | 4 | ⚠️ 源码被注释，无法精确 |
| `AlchemyUnlocked` | 4 | ✅ |
| `ChaosUnlocked` | 4 | ✅ |
| `NoRecentChaosEncounter` | 4 | ✅ |
| `SpellDropRequirements` | 4 | ✅ |
| `LateHammerLootRequirements` | 4 | ✅ |
| `NoRecentInspectPointUsed` | 12 | ✅ 调查点 |

> **进度：前 22 个高频条件组已全部覆盖**（除 `MailboxUnlocked` 因源码注释无法精确）。

### 下一步可扩

1. **Hades I 的 NPC 剧情链** —— `NPCData.lua` 里 `RequiredTextLines` 的组合（例如某段对话需要先听过哪几句）
2. **Hades I 的商店解锁** —— 承包商、命运清单、骨头商铺的解锁条件
3. **Hades II 武器形态的裸 ID 条目（中文名待补）
4. **`RequiredAnyTextLines` 类的多选一解锁组合** 的通用解释

### Hades I 还可以补

- NPC 初次相遇条件（`NPCData.lua` 的 `RequiredTextLines`）
- 剧情节点解锁链（`DeathLoopData.lua` 的 `RequiredFalseTextLinesThisRun` 组合）
- 商店解锁（承包商、命运清单、骨头商铺）
- 二代武器形态的 `BaseStaffAspect2` 等裸 ID 条目（中文名待补）

---

## 八、踩过的坑

| 坑 | 现象 | 解法 |
|---|---|---|
| 武器名手抄错 | 「盾4」查不到 | 从 `HelpText.zh-CN.sjson` 提取官方名 |
| 短别名抢匹配 | 「xbox版哈迪斯存档」命中「哈迪斯」NPC | 别名按**长度降序**匹配 |
| 旧条目抢新条目 | 「畅通无阻」命中旧的世界升级条目 | 长度相同时，**有 `answer` 的优先** |
| kind 没登记 | 新类别的条目被 merge 清掉后不回来 | 同步更新 `MANAGED_KINDS` |
| 源码被注释 | 信箱解锁条件读不出 | 如实说明「源码被注释，无法精确」 |
| 中文数字不识别 | 「盾四」查不到 | 正则 `[1-5一二三四五]` |
| 文档编码 | PowerShell 5.1 把 UTF-8 脚本读成 ANSI，中文全变乱码 | 脚本一律用纯 ASCII 注释，或走 `-EncodedCommand` |

---

## 九、原则

1. **每个结论都要能回溯行号。** 没行号的写「社区通识」，不混进源码结论。
2. **查不到就说查不到。** 写明扫了哪些文件、为什么没找到。
3. **别名宁多勿少。** 玩家的叫法千奇百怪，多写几个别名几乎没有成本。
4. **官方名从文本文件取。** 不要自己翻译，不要凭记忆。
5. **改完必须测。** 至少测 3 种问法（正式名 / 俗称 / 口语）。

---

## 十、2026-11-26 21:00 巡检轮次（盾2/盾3 质疑）

### 缺口来源

```
[19:35:14] group:433850751  @杜莎复活中。。 数据库里貌似把盾3，盾2弄混了
```

### 一、用户到底看到了什么

从 `C:\qq-bridge\state\tool-calls.jsonl` 还原当天 10:07–10:09Z（=本地 18:07–18:09）三次回答：

| 时间(UTC) | bot 原话（节选） | 判定 |
|---|---|---|
| 10:07:45 | 「盾3是混沌形态，玩法就一句话：先用冲撞…」 | ✗ 反了 |
| 10:08:33 | 「哦对，是我叫错了——打「盾3」指的是混沌形态这点没变」 | ✗ 仍反 |
| 10:09:06 | 「宙斯形态（ShieldTwoShieldTrait）…**它是盾2**；混沌形态（ShieldRushBonusProjectileTrait）…**这才是盾3**」 | ✗ 最后一次仍是反的 |

**所以用户的质疑成立**——18:09 那次回答把盾2/盾3 说反了。19:38 生成 `aspect_map.json` 时修正，
但那条 QQ 消息一直没标记已读，于是 19:48、21:08 两轮巡检都把它重新抓出来。

### 二、源码核对（权威）

`Scripts/WeaponUpgradeData.lua` 的 `ShieldWeapon` 数组（198 行起），编号 = 数组下标：

| 项 | 行号 | TraitName | Image | 官方名（HelpText.zh-CN.sjson） |
|---|---|---|---|---|
| 盾1 | 200–207 | `ShieldBaseUpgradeTrait` | Codex_Portrait_Shield | 扎格列欧斯形态 :2943 |
| 盾2 | 208–217 | `ShieldRushBonusProjectileTrait` | Codex_Portrait_ShieldAlt01 | **卡俄斯形态** :2973 |
| 盾3 | 218–227 | `ShieldTwoShieldTrait` | Codex_Portrait_ShieldAlt02 | **宙斯形态** :2958 |
| 盾4 | 228–242 | `ShieldLoadAmmoTrait` | Codex_Portrait_ShieldAlt03 | 贝奥武夫形态 :2988 |

同时把 24 个形态全量核对了一遍（六武器 × 四形态），**现行映射全部正确**。

### 三、顺着质疑查出的 3 个真实缺陷

1. **「盾2怎么解锁」答非所问**
   `aspect_shield2` 的别名抢在 `ShieldRushBonusProjectileTrait` 之前命中，只返回
   【效果】+【容易搞混】，**完全没有解锁条件**。盾3 同病。

2. **「第二个盾形态」查不到**
   数量词在前的问法（第二个盾形态 / 第2个盾形态）一条别名都没覆盖，`lookup` 返回 None。

3. **24 条形态【效果】全部半残**
   `gen_aspects_final.py` 的 `clean_desc` 只删 `{...}`：
   - 漏掉 `\Column 380` 布局标记 → 「投盾奖励：\Column 380」
   - 数值占位符删空后只剩冒号 → 「额外攻击与移动速度：」
   - `{#ItalicFormatDark}` 之后的风味引文被保留 → 「…所有甘泉来自原始的地下深渊；只有一件精美的物品作证。」

### 四、修了什么

| 文件 | 改动 |
|---|---|
| `data/aspects_full.json` | 24 条【效果】重写：砍引文、清 `\Column`、图标译词、占位符统一 `〔名〕` 并附注「随形态等级 1~5 变化」 |
| `data/aspect_map.json` | 盾2/盾3 补【解锁方式】（Costs 实测 1/2/3/4/5、2/2/3/4/5）；盾3「回旋盘」纠正为官方「风暴之盾」；别名补「第二个盾形态」等 9 个变体 |
| `index/recipe_lib.json` | `merge_faq.py` 合并（hades1 242 / hades2 557，数量不变、内容更新） |

关键字全部换成**官方中文名**（从 `HelpText.zh-CN.sjson` KeywordText 提取，非自译）：

| 占位符 | 旧（自译，错） | 新（官方） | 出处 |
|---|---|---|---|
| `ZeusAspect` | 回旋盘 | **风暴之盾** | :4108 |
| `GilgameshSpecial` | 撕裂 | **致残** | :4183 |
| `TalosAspect` | — | 磁力勾拳 | :4123 |
| `Tackle` | 冲撞 | 奔牛冲撞 | :3966 |
| `BlinkSpecial` | 冲刺特殊 | 冲刺上勾拳 | :3993 |
| `GuanYuAspect` | — | 冷艳锯 | :4128 |
| `RamaSpecial` | — | 同甘共苦 | :4153 |
| `LuciferSpecial` | — | 地狱烈焰 | :4173 |
| `BeowulfTackle` | — | 巨龙怒袭 | :4163 |

### 五、验证

```
A) 16 种问法（编号/中文数字/全名/俗称/解锁）  全命中正确条目，解锁类含【解锁方式】 ✅
B) 24 条效果段脏数据（\Column / 格式标记 / 未解析占位符 / 英文残留）  0 条 ✅
C) 全库 799 条形态映射矛盾  0 条 ✅
D) 四个计划任务 HadesKB/DshWeb/QqBridge=Running、NeroNet=Ready ✅
E) authToken 刷新 len=43 changed=True ✅
```

### 六、教训（本轮新增）

> **sjson 的 `{#ItalicFormatDark}` 之后是风味引文，不是机制。**
> 清洗必须显式砍掉，否则「投盾奖励：\Column 380 所有甘泉来自原始的地下深渊」
> 这种句子会原文照搬进效果说明。

> **占位符删成空比留着更糟。**
> 删 `{$TooltipData.X}` 会留下「投盾奖励：」这种半空句子。正确做法是替换成
> `〔名〕` 并注明「随等级变化」，既不编数字也不留空。

> **`{!Icons.X}` 是内容，不是噪音。**
> 直接删会得到「击中附有 的敌人」「你的 和 会降低」。必须按图标语义译词：
> `Ammo`→血石、`HealthDown_Small`→生命上限、`HealthRestoreHome`→生命回复、`RightArrow`→→。

> **招式名必须查 KeywordText，不能凭印象。**
> 本轮一度把 `ZeusAspect` 写成"回旋盘"、`GilgameshSpecial` 写成"撕裂"，
> 查 `HelpText.zh-CN.sjson:4108/4183` 才知道官方是「风暴之盾」「致残」。
> 这跟之前 `RarityBonus` 那次是同一个坑：**看到相关字段就当答案**。

> **「用户质疑了但库是对的」也要继续查。**
> 本轮结论是"映射正确"，若就此收工，会漏掉上面三个真实缺陷。
> 质疑的价值不只在被质疑的那一条，而在它指向的整片区域。

### 七、遗留（本轮未处理，下轮接手）

1. **`preset "qq-chat"` 缺失**：`bridge.out` 每 5 分钟报一次
   `⛔ 群聊/仿真会话缺少 preset "qq-chat"`，黑话学习会话（group:958971920）持续创建失败。
   需跑 `node scripts/setup-dsh.mjs` 或把 `qq-chat` 加回 DSH 可用 preset 清单。

2. **`weapon` 字段全为 `null`**：`merge_faq.py` 第 53 行硬编码 `"weapon": None`，
   而 `recipe_lookup.lookup()` 第 5 步「武器+序号」分支依赖 `r.get("weapon") == weapon`，
   所以该分支对 data 合并来的条目**永远走不通**，目前全靠别名兜底。
   根治：给 data 条目声明 `weapon`，或让 merge 保留该字段。

3. **`LoadAmmo` 关键字无官方中文名**：KeywordText 里查不到，暂按语义记为「装填」。

### 八、追加修复（21:19）：`recipe_lookup.py` 三处存量缺陷

修盾2/盾3 的过程中顺带扫出，都在 `tools/recipe_lookup.py`：

| # | 缺陷 | 现象 | 修法 |
|---|---|---|---|
| 1 | `HINTS["涅墨西斯"] = "SwordAmmoWaveTrait"` | 指向源码 `WeaponUpgradeData.lua:20` 里 **`--` 注释掉的废弃名**，查「涅墨西斯」返回 None | 改为 `SwordCriticalParryTrait` |
| 2 | 3.5 步「武器名对不上就退化到全库取第 n-1 个」 | **张冠李戴**：全库第 1 条是 `aspect_map_all`，于是「盾 4」答成**剑1**、「弓 2」答成**盾2**、「炮 1」答成**总表** | 删掉全库 fallback，改按 title 的「盾N = …」前缀精确匹配 |
| 3 | 第 5 步「武器+序号」依赖 `r["weapon"]` | `merge_faq.py:53` 硬编码 `"weapon": None`，该分支**永远走不通**；docstring 自己承诺支持的「矛的第四形态」实测查不到 | `cands` 为空时用 title 兜底 |
| 4 | 只问武器名（「混沌之盾」） | `if weapon and not num` 要求 `len(cands)==1`，而 cands 恒空 → 返回 None，用户体验「没有找到」 | 该分支返回形态对照总表 `aspect_map_all` |

### 九、本轮自己踩的坑（回归事故，记下来）

给 `aspect_map_all` 加别名时图省事，把**裸武器名**（「冥界之刃」4 字）塞了进去。
结果它抢走了「冥界之刃**第一**形态」（7 字）—— 因为 24 条只登记了阿拉伯数字别名
（`冥界之刃第1形态`），问法里的「第一形态」匹配不上，于是短别名赢了。**22 项回归**。

修法三件套：
1. 撤掉 6 个裸武器名别名（保留「武器形态有哪些」这类短语）
2. 给 24 条补 7 个中文数字变体：`冥界之刃第一形态` / `冥界之刃第一个形态` /
   `剑第一形态` / `剑第1个形态` / `剑一形态` / `冥界之刃一形态` / `冥界之刃的第一形态`
3. 只问武器名的场景交给 `lookup` 代码处理（返回总表），不靠别名

> **教训：加别名前先想它会不会抢更细的问法。**
> `lookup` 别名按**长度优先**，短别名本来吃亏 —— 但如果长别名没覆盖用户的真实写法
> （中文数字 vs 阿拉伯数字、带不带「个」、带不带「的」），短别名就会赢。
> 补别名要么补全变体，要么别加。

> **教训：改完必须跑全量回归，不能只测改的那几条。**
> 这次是 96 种问法的穷举脚本抓住的回归。只测「盾2」是发现不了的。

### 十、追加验证（21:22，重启后）

```
A) 24 形态 × 4 问法 = 96 项                          0 失败 ✅
B) 重点回归 11 条（矛的第四形态/盾 4/弓 2/拳 3/炮 1/涅墨西斯/第二个盾形态…）  0 失败 ✅
C) 俗称 18 条（涅墨西斯/阿喀琉斯/卡俄斯/喀戎/赫拉/塔罗斯/厄里斯/赫斯提亚…）    0 失败 ✅
D) 只问武器名 6 条 → 全部返回总表                    0 失败 ✅
E) MCP hades_recipe 实际输出 6 条                    全部完整 ✅
F) 进程时间线：recipe_lookup.py 21:19:21 / recipe_lib.json 21:19:22
   MCP pid 51168 启动 21:19:58、pid 40192 启动 21:21:33 —— 均晚于修改 ✅
G) 四任务 HadesKB/DshWeb/QqBridge=Running、NeroNet=Ready ✅
```

### 十一、巡检脚本自身修复（21:22）：同一个缺口不再每小时重报

**问题**：`scan_gaps.py` 的 `scan_activity()` 每次扫 `qq-activity.log` 全部 4000 行，
历史上被质疑过的消息永远不会消失。于是 19:35 那条「盾3盾2弄混了」在 19:48、21:08
两轮巡检里被重复报出，本轮又报一次 —— 差点被当成"还有问题没修"。

**修法**：引入已处理台账 `_work/gaps_handled.json`

```
key 格式 = 类型|时间|内容前80字
例：user_challenge|19:35:14|@杜莎复活中。。 数据库里貌似把盾3，盾2弄混了
```

- `load_handled()` 读台账，`make_key()` 生成稳定 key
- 扫描后 `split_handled()` 拆成「未处理 / 已处理」
- 报告仍单列统计：`> 另有 N 条已处理并记账，本轮不再重复报`
- 无新缺口时文案改成「没有发现**新**缺口」

**效果**（同一份日志，改前 / 改后）：

```
改前：缺口合计 1 条（推脱0 / 质疑1 / 未命中0 / 库缺0）
改后：新增缺口 0 条（推脱0 / 质疑0 / 未命中0 / 库缺0）；已处理跳过 1 条
```

> **教训：巡检工具本身也要防"重复劳动"。**
> 一个只会报「历史上所有问题」的巡检器，改造价值会随时间归零 ——
> 因为信噪比一直下降，最后没人看得懂哪条才是新的。

> **教训：修完要记账，记账要带证据。**
> 台账里不能只写「已修」，要写清结论、依据行号、改了哪些文件，
> 否则三个月后回来看，没人知道当时为什么判定它已解决。

---

## 十一、2026-11-26 22:00 巡检轮次（巡检器自身缺陷 + 13 条推脱）

### 缺口来源

```
| 类型 | 数量 |
| 回答推脱 | 13 |
| 用户质疑 | 0（另有 1 条误报，已修词表） |
```

### 一、最大发现：巡检器的 A 类检测「100% 失效」

这轮一开始只报了 1 条质疑：「你是不是欠我几瓶酒」——查下去发现是**群友开玩笑**，
bot 随后还自查纠正了自己（先说蜜酒不可逆，查 `Dusa_ChoiceText01` 后承认能退）。

真正的问题是：**回答推脱（A 类，最重要的一类）从来没被有效检测过。**

| 扫描对象 | 实际抓到 |
|---|---|
| `bridge.out` 里含「AI 内部输出」的行 | **只有 1 行**（bot 的内心独白），推脱 0 条 |
| `tool-calls.jsonl` 里 `qq_send_message` 的真实回复 | **50 条，其中 13 条含推脱词** |

原来的 `scan_bridge_log()` 只看前者 —— **漏检 13/13**。原因是 bot 发给用户的话走
`qq_send_message` 工具，记在 `state/tool-calls.jsonl`，`bridge.out` 里根本没有。

修法：新增 `scan_sent_messages()` 扫 tool-calls.jsonl，与原有通道合并。
修完后同一份日志立刻报出 13 条推脱。

### 二、C 类误报

`CHALLENGE` 里的裸「你是不是」把「你是不是欠我几瓶酒」判成质疑。

修法：删掉裸词，只留带宾语的（你是不是搞错/弄错/又/瞎），再加负向词兜底
（欠我、欠你、几瓶酒、哈哈、开玩笑、夸你…）。

### 三、13 条推脱逐条处置

| 时间 | 问题 | 处置 |
|---|---|---|
| 06:14:19 | 矛2解锁 | **已能答**（SpearTeleportTrait 有完整解锁链，当时没查到） |
| 06:15:13 | 形态界面怎么开 | **本轮补条目** `aspects_ui_unlock` |
| 06:41:36 | 卡戎好感上限 | 已能答（romance_gift_mechanic） |
| 09:03:16 | 三头犬追逐战删没删 | 合理推脱（版本历史不在游戏资源里） |
| 09:07:18 / 11:34 / 11:41 / 11:52 / 11:55 | 纱线数值（5 次） | **已能答**（19:46 补的 val_yarn_final，1402 字） |
| 10:33:40 | 「马头」是谁 | 合理推脱（NPCData/CodexData/zh-CN Text 全库 grep 无命中） |
| 12:07:40 | 爱神特攻倍率 | **本轮补条目** `val_aphrodite_secondary` |
| 13:37:49 | 强弓手射几箭 | **本轮补条目** `enemy_shadebow_unit` |
| 13:51:00 | 墨利诺厄年龄 | 合理推脱（无官方数字） |

### 四、本轮补的 3 条（都带行号）

**1. `enemy_shadebow_unit` — 强弓手**
`EnemyData.lua:6280` 血量 450；`WeaponData.lua:3444` 的 `ShadeBowRanged` 给出一整套行为参数：
攻击距离 920、蓄力 1.35 秒（固定）、前摇 0.5 秒、攻击后硬直 1.0 秒、
蓄力时跟踪但开火瞬间不转向、打完躲掩体 1.7 秒 —— 这些比"射几箭"更能指导实战。

「一次射几箭」**确认查不到**，条目里写明扫过：
`WeaponData.lua`（`NumProjectiles`/`Projectile`/`ProjectileAngle` 各 0 处）、
`EnemyData.lua`、无 `ProjectileData.lua`、`ShadeArrow` 全库 0 处。

**2. `aspects_ui_unlock` — 形态界面怎么开**
`GameStateFlagData.lua:13-17` 给出真实条件：**六把武器全解锁 + 生涯拿到过 ≥1 个泰坦之血**，
缺一不可。`RoomManager.lua:1534-1536` 是运行时置真点。

这条**顺带纠正了 bot 之前的错误说法**：「泰坦之血够就能献」并不成立，得先把六把武器凑齐。

**3. `val_aphrodite_secondary` — 爱神特攻倍率**
`TraitData.lua:8115` 的 `AphroditeSecondaryTrait` 继承 `ShopTier1Trait`：
基础 `BaseValue = 1.8`（乘算）× 稀有度倍率（:17-32 的 1.0 / 1.3~1.5 / 1.8~2.0 / 2.3~2.5）。
实际倍率 = 1.8 × 档位倍率，稀有以上是区间。

### 五、又踩一次「改 A 坏 B」

上一轮为了让「混沌之盾」这种单问武器名有答案，加了「没报第几形态 → 返回形态总表」。
这轮它把 **「强弓手」答成了武器形态表**（因为含「弓」字被 `WEAPON_HINTS` 捕获）。

修法：该分支加敌人词排除（手/怪/兵/敌人/头/虫/兽/骑士/卫兵/Boss），
同时新建 `enemy_shadebow_unit` 条目，让「强弓手」在别名阶段就先命中敌人条目 —— 双保险。

### 六、验证

```
A) 本轮 3 条新条目 × 多种问法（12 项）        全命中，内容含关键数字 ✅
B) 「强弓手/弓箭手」不再错答成武器表             ✅
C) 「弓」等纯武器名仍返回总表（无回归）           ✅
D) 上一轮 96 项穷举回归                        0 失败 ✅
E) MCP hades_recipe 实际输出 5 条               全部完整 ✅
F) 进程时间线：代码 22:02:46 / 库 22:02:47
   MCP pid 49092@22:03:48、50184@22:05:16 —— 均晚于修改 ✅
G) 四任务 HadesKB/DshWeb/QqBridge=Running、NeroNet=Ready ✅
H) 13 条推脱全部记账，重跑扫描：新增 0 / 已处理跳过 14 ✅
```

### 七、教训

> **巡检器要验证自己扫的数据源到底有没有内容。**
> `scan_bridge_log()` 写的逻辑没错，但它扫的 `bridge.out` 里只有 1 行独白 ——
> 一个「永远返回 0 条」的检测器，看起来和「系统很健康」一模一样。
> 上线任何检测器，先跑一遍确认它**能抓到已知的真问题**，否则它只是装饰。

> **「0 条缺口」要分清是「没问题」还是「没看见」。**
> 昨晚 19:48 首轮报「推脱 0 条」，当时以为是系统健康，实际是漏检。
> 现在加了 `scan_sent_messages()`，13 条一下全冒出来了 —— 这才是真实基线。

> **同一类改动第二次伤到自己：加宽匹配就会伤到旁支。**
> 上一轮加别名抢走了「冥界之刃第一形态」，这一轮加「武器名→总表」抢走了「强弓手」。
> 两次都是「为了让 X 能答，放宽了匹配」，然后 Y 被误吸。
> **放宽匹配时必须同时想一遍：还有哪些实体长得像？**（武器 ↔ 敌人、短名 ↔ 长名）

> **查不到的项，价值不在「查不到」，而在「扫过哪些文件」。**
> 强弓手射几箭查不到，但把 `WeaponData.lua` 里三个字段各 0 处、
> 没有 `ProjectileData.lua`、`ShadeArrow` 0 处写清楚之后，
> 下次就不会有人再花 20 分钟重走一遍。

---

## 十二、2026-11-26 23:00 巡检轮次（hades2 杖特攻 + 双重祝福）

### 缺口来源

```
| 回答推脱 | 2 |
| 用户质疑 | 0 |
```

```
[14:50:47 UTC] 查了几轮没找到杖1（女巫之杖扎格列欧斯形态）特攻的伤害类型标注——
               二代的伤害类型字段是 DamageType，但杖特攻那段的定义我取不到…
[14:51:19 UTC] 「双审批」这个词我没对上号，游戏里没这种叫法（库里查不到）
```

### 一、第 1 条：bot 不只是「取不到」，是**找错了字段**

bot 的判断是「二代的伤害类型字段是 DamageType」。追下去发现这个前提就错了：

| 检查项 | 结果 |
|---|---|
| hades2 里 `DamageType` 的取值 | 只有 `Ally` / `Enemy` / `Neutral` —— **阵营归属**，不是物理/魔法 |
| 武器文件里的 `Physical` / `Magical` | 全是**音效路径名**：`MelinoeAxePhysicalChargeUp`、`MelMagicalCharge` |
| `ProjectileData_Melinoe.lua` | 只有震屏/音效/击退，无属性字段 |
| `PlayerProjectiles.sjson` | 有真身，但同样**没有** DamageType / Element |

**结论：Hades II 的数据层根本没有「物理 vs 魔法/特效」这个分类。**
名字里带 Physical/Magical 的只有音效文件名，暗示设计倾向，不参与伤害结算。

真正的数值在 `Game/Projectiles/PlayerProjectiles.sjson`：

| 弹体 | 行号 | Damage | 范围 | 其它 |
|---|---|---|---|---|
| `ProjectileStaffBall`（普通特攻） | :1616 | **40** | 0（单体） | HOMING、Range 880、Speed 5000、命中 0.5s 硬直 |
| `ProjectileStaffBallCharged`（蓄力特攻） | :1702 | **80** | 330 | BlastSpeed 3000、Range 880 |

武器侧 `WeaponData_Staff.lua:360` 的 `WeaponStaffBolt` 只放速度和冷却修饰，
伤害完全由弹体决定。

新条目 `h2_staff_special` 把「为什么查不到」也写进去了：
扫过 `WeaponData_Staff.lua`（561 行）、`WeaponData_Axe.lua`、`WeaponData_Dagger.lua`、
`ProjectileData_Melinoe.lua`、`PlayerProjectiles.sjson`，并给出各自结论。

### 二、第 2 条：「双审批」是错别字，用户随后自己澄清了

```
22:50:41  @你 如何评价双审批
22:51:19  bot：这个词我没对上号…你是指双神祝福吗
22:53:01  @你 双重祝福        ← 用户自己澄清
```

所以这不是「库里没有」，是**玩家用词不标准**。bot 的反问处理是对的，
但更省事的做法是直接把常见错别字收进别名。

新条目 `h2_duo_boon`，别名包含「双审批」「双神户」，同时给了机制：

```lua
-- TraitData_Talent.lua:529-553（PotionPoseidonTalent）
IsDuoBoon = true
LinkedGod = "PoseidonUpgrade"
GameStateRequirements = {
    NamedRequirements = { "SeleneDuosUnlocked" },        -- 先解锁
    OrRequirements = {
        { { PathTrue = { "CurrentRun","Hero","MetGods","PoseidonUpgrade" } } },   -- 遇见过该神
        { { PathTrue = { "CurrentRun","Hero","TraitDictionary","ForcePoseidonBoonKeepsake" } } }, -- 或带强制信物
    },
}
```

其它神（Demeter :920、Apollo :1265）结构完全一致。官方译名「双重祝福」
出自 `HelpText.zh-CN.sjson:8940`。

### 三、第三次踩同一个坑：放宽匹配就伤旁支

| 轮次 | 放宽了什么 | 谁被误伤 |
|---|---|---|
| 21:00 | 给总表加裸武器名别名 | 「冥界之刃第一形态」被抢（22 项回归） |
| 22:00 | 「只问武器名 → 返回总表」 | 「强弓手」答成武器表 |
| **23:00** | 同上，已加敌人词排除 | **「杖1特攻」答成 hades1 武器表** |

这轮修法：`MOVE_WORDS`（特攻/特殊/普攻/攻击/投弹/冲刺/伤害/效果/数值/倍率/怎么打/流派/配装/Build）。
问句里出现招式词，说明问的是**某个招式的细节**，不是「这武器有哪些形态」，不返回总表。

> **教训：这已经是第三次了 —— 该把它提到「原则」层面。**
> 每次「为了让 X 能答而放宽匹配」，都要立刻问自己：
> **还有哪些实体长得像 X？** 并且用穷举脚本把整片区域跑一遍，而不是只测改的那条。
> 前两次都靠穷举抓回来，这次是新条目先兜住了（别名优先），但底层分支仍有隐患。

### 四、验证

```
A) 本轮 2 条 × 多种问法（10 项）              全命中 ✅
B) 「杖1特攻/杖特攻伤害」不再返回武器表         ✅
C) 累积回归：96 项穷举 + 22:00 轮 + 21:00 轮   全通过 ✅
D) MCP hades_recipe 实际输出 6 条             全部完整 ✅
E) 进程时间线：代码 23:02:33 / 库 23:02:33
   MCP pid 8728@23:03:21、43088@23:04:50 —— 均晚于修改 ✅
F) 四任务 HadesKB/DshWeb/QqBridge=Running、NeroNet=Ready ✅
G) 2 条推脱记账，重跑扫描：新增 0 / 已处理跳过 15 ✅
```

### 五、教训

> **「查不到」有时不是数据缺失，是找错了字段名。**
> bot 认定 DamageType 是伤害类型，于是反复在武器/弹体定义里找它 ——
> 但这字段在二代只表示阵营。**先验证字段语义，再往下钻**，
> 否则越查越远，最后得出「资料库缺数据」的错误结论。
> 判断字段是什么，看它的**取值集合**最可靠（这里取值就 3 个，一眼就知道是阵营）。

> **玩家的错别字也是别名。**
> 「双审批」→「双重祝福」是语音输入错误，用户自己都澄清了。
> 收进 aliases 几乎零成本，下次就能直接答，不用再反问一轮。

> **反问一次是有价值的，但要留下痕迹。**
> bot 22:51 反问「你是指双神祝福吗」是对的 ——
> 但如果不把这次澄清变成库里的别名，下次遇到同一个错别字还要再问一遍。

---

## 十三、2026-11-27 00:00 巡检轮次（零真实缺口 + C 类误报第 2 例）

### 缺口来源

```
| 回答推脱 | 0 |
| 用户质疑 | 1（误报） |
```

```
[23:22:52] group:958971920 影之刃0能跟仁王一行就不错了
```

### 一、真实缺口 = 0，这条是误报

`CHALLENGE` 里的裸「错了」命中了「不**错了**」。

查上下文（`qq-activity.log` 23:21–23:37）：

```
23:21:16  我云的，感觉影之刃0能和那几个夯的在一行没啥道理
23:21:51  仁王3排这么高？
23:21:59  我感觉仁王3很屎
23:22:52  影之刃0能跟仁王一行就不错了      ← 被误判
23:29:34  感觉动作系统应该也碰瓷不了仁王
```

这是 **group:958971920** 在聊**别的游戏**（影之刃0 / 仁王3 / 红色沙漠），
而且 `tool-calls` 里该时段 **send_message 0 条** —— bot 一条都没回。

跟 Hades 无关，跟 bot 无关，纯粹是关键词跨词碰撞。

### 二、修法

| 改动 | 内容 |
|---|---|
| 去掉裸「错了」 | 改成带上下文的 14 个：你错了/说错了/答错了/写错了/弄错了/算错了/讲错了/搞反了/说反了… |
| `CHALLENGE_NEG` 扩充 | 加「不错/不赖/挺好/还行/蛮好/好评」（夸奖不是质疑）|
| 再加别的游戏名 | 影之刃/仁王/黑神话/只狼/红色沙漠/艾尔登 —— 出现这些说明在聊别家 |

### 三、双向验证（这是关键 —— 不能只管排误报，把真质疑也干掉）

```
一、误报必须被排除（期望 False）                     6/6 ✅
   影之刃0能跟仁王一行就不错了 / 我感觉仁王3很屎 /
   你是不是欠我几瓶酒 / 不赖 / 这游戏挺不错的 / 黑神话做得不错

二、真质疑必须仍命中（期望 True）                    7/7 ✅
   数据库里貌似把盾3，盾2弄混了 / 你刚才说错了 /
   这个答案不对 / 你是不是搞错了 / 你答错了，重塑应该是 8 秒 /
   又翻了半天还是没找到 / 你搞反了，盾3才是宙斯
```

### 四、本轮不需要重启服务（有依据，不是省事）

| 改动 | 是否影响运行服务 |
|---|---|
| `tools/scan_gaps.py`（词表） | ❌ 独立巡检脚本 |
| `_work/gaps_handled.json`（台账） | ❌ 数据文件 |

实测确认：全库 grep `scan_gaps`，只有 `_work/` 下 9 个工具脚本引用；
`hades_kb_server.py` 与 `tools/hades_kb_mcp.py` 均 **False**，`C:\qq-bridge\src\*.js` 也 **无引用**。

所以按「不做无谓改动」原则跳过重启，只做状态确认：
```
HadesKB = Running    DshWeb = Running
QqBridge = Running   NeroNet = Ready
```

### 五、本轮还修了我自己的一个查询 bug

前几轮查日志时用 `\[HH:MM\]` 正则，但日志格式是 `[HH:MM:SS]`，
所以**一直匹配为空** —— 22:00 轮和 23:00 轮各有一次查到空输出，
当时差点误判成「日志轮转了」。本轮修正为 `\[HH:MM:SS\]` 立刻拿到 24 行。

> **教训：查不到东西时，先怀疑自己的查询条件，再怀疑数据不存在。**
> 这跟「DamageType 找错字段」是同一类错误 —— 都发生在「取数」这一层，
> 却很容易被误读成「数据缺失」。

### 六、验证汇总

```
A) 词表双向验证 13 项（6 排除 + 7 命中）     全通过 ✅
B) 重跑扫描：新增 0 / 已处理跳过 15           ✅
C) 误报已记账（台账 17 条）                   ✅
D) 四任务 Running，未重启（无需重启，已证依据） ✅
```

### 七、教训

> **关键词匹配要注意「跨词碰撞」。**
> 「不**错了**」里藏着「错了」，「**还是有**点意思」里藏着「还是有」。
> 短词做检测一定要配负向词，或者干脆只认带上下文的完整短语。

> **检测器和被检测系统要分开验证。**
> 误报（false positive）会让运维不断追空气，漏报（false negative）会让问题烂在库里。
> 本轮两次误报都是「排掉了，但要确认没把真问题一起排掉」——
> 用正样本 + 负样本各跑一遍，是这个改动唯一可靠的验收方式。

> **改完先判断「要不要重启」，而不是无脑重启。**
> 重启会中断正在服务的会话。先确认改动是否在运行进程的加载路径上，
> 有依据地跳过，比机械执行流程更负责。

---

## 十四、2026-11-27 01:00 巡检轮次（**库建得再好，bot 不用等于白建**）

### 缺口来源

```
| 回答推脱 | 3 |
| 用户质疑 | 1（00:58:38「盾3盾2写反了」，上一轮漏检的）
```

### 一、最严重的发现：bot 全程 0 次调用 `hades_recipe`

复盘 00:43–00:59 那 16 分钟的全部工具调用：

| 工具 | 调用次数 |
|---|---|
| `hades_source` | **20+** |
| `hades_search` | 3 |
| `hades_entry` | 3 |
| **`hades_recipe`** | **0** |

结果：
- 问「杖1特攻伤害」→ 翻源码翻不到 → 「我取不到那一段」（而 `h2_staff_special` 里 Damage=40/80 早就在库里）
- 问「双重祝福」→ 翻了 10 次源码才拼出来（而 `h2_duo_boon` 里是现成的）
- 说「盾3冲撞接强化投盾」（**答反了**，正确是盾2）
- 用户纠正后还回「**编号谁叫盾2盾3，库里没写死**」—— 而库里 `aspect_map_all`、`aspect_shield2/3`、24 条形态**全都写死了编号**

### 二、根因：两个设计层面的问题

**根因 1：`hades_recipe` 的工具描述把自己限定死了**

```python
"description": "**【怎么解锁】专用工具**。回答「X 怎么解锁 / 怎么获得 / 需要什么条件」"
               "这类问题时优先用它…… 覆盖：两作全部武器形态（Aspect）的解锁条件。"
```

模型读到「怎么解锁专用」，问**数值/编号/机制**时自然就绕开它了。
但 recipe_lib 里实际有大量非解锁内容：编号对照、数值、倍率、机制、敌人参数、误解纠正。

**根因 2：`hades_entry` 只返回游戏文本原文**

```python
def tool_entry(args):
    d = api_get("/entry", params)     # 走 HTTP，查源码符号的原文
    ...
```

`tool_entry("ShieldRushBonusProjectileTrait")` 返回的是 sjson 里的多语言原文，
**看不到 recipe_lib 里 title="盾2 = 混沌之盾第二形态「卡俄斯形态」"**。
bot 拿这个结果，自然得出「库里没写死编号」。

### 三、修了什么

| # | 改动 | 内容 |
|---|---|---|
| 1 | `hades_recipe` 描述 | 改成「**知识库条目速查 · 首选工具**」，逐条列出编号/解锁/数值/机制/敌人参数/误解纠正六类用途，并明说「hades_entry 只看得到原文、hades_search 只做相似度检索，凡涉及编号/数值必须先调本工具」 |
| 2 | `tool_entry` 实现 | 先查 `recipe_lib`（条目 id 相同 **或** eid 精确出现在 aliases 里）→ 命中就返回完整答案；否则退回 HTTP `/entry` 原文 |
| 3 | `scan_gaps` CHALLENGE | 补「写反了 / 标反了 / 顺序反了」（上一轮漏检了 00:58:38 那条真质疑） |
| 4 | 新条目 `h2_torch_special` | 火炬特技：`SpeedPropertyChanges → ChargeTime`（:187-192），普攻才是 `Cooldown`（:165-168）|

### 四、修复效果（实测）

```
修复前：tool_entry("ShieldRushBonusProjectileTrait")
        → == 条目 X（共 N 条语言记录）== zh-CN: ...  ← 看不到编号

修复后：tool_entry("ShieldRushBonusProjectileTrait")
        → 【盾2 = 混沌之盾第二形态「卡俄斯形态」】 · 武器形态 · HADES1
          【盾2 · 混沌之盾「卡俄斯形态」】 TraitName：...
          【解锁方式：普通形态，直接买】...
```

同时 `tool_entry("Dusa_0009")` 仍能正常走原文通道（返回 10 条多语言记录），旧功能没坏。

### 五、验证

```
A) tool_entry 返回编号：盾2/盾3/盾4/矛4/剑2                5/5 ✅
B) tool_entry 回退路径正常（Dusa_0009 走原文）              ✅
C) hades_recipe 描述含「首选工具/数值/编号」                 ✅
D) scan_gaps 抓到「盾3盾2写反了」，玩笑话仍排除              ✅
E) 新条目 h2_torch_special × 5 种问法                      全命中 ✅
F) 回归：杖1特攻/双重祝福/盾2/盾3/混沌之盾/强弓手           全通过 ✅
G) 进程时间线：hades_kb_mcp.py 01:02:17 / recipe_lib 01:02:06
   MCP pid 15472@01:02:56、43464@01:04:27 —— 均晚于改动 ✅
H) 四任务 Running ✅
I) 4 条记账，重跑扫描：新增 0 / 已处理跳过 19 ✅
```

### 六、教训（本轮最重要）

> **「库里有」≠「bot 会用」。这是两件事，必须分开验证。**

前六个轮次我一直在补数据：补盾2/盾3、补纱线、补强弓手、补杖特攻、补双重祝福……
每轮都用 `lookup()` 验证「能查到」，然后就认定修好了。

**但从来没验证过「bot 在真实对话里会不会调用它」。**

这轮暴露出来的事实是：`h2_staff_special` 建了 2 小时，bot 一次没用过；
用户问同一个问题，它还在翻源码说「取不到」。
**数据价值和可达性完全是两回事。**

> **工具描述就是 prompt。**
> `hades_recipe` 的描述写着「怎么解锁专用」，模型就真的只在该用途下用它 ——
> 哪怕它实际能答的东西是描述的十倍。
> 写工具描述时，要按「我希望模型在什么场景想到我」来写，而不是按「我最初为什么造它」。

> **同一个知识，两条通道返回不同结论，比两条都返回空更危险。**
> `hades_recipe("盾2")` 说「盾2 = 卡俄斯」，
> `hades_entry("ShieldRushBonusProjectileTrait")` 什么编号都不说，
> 于是 bot 同时持有两个结论，选了错的那个（「库里没写死」）。
> 修复方式是让两条通道**指向同一份真相**，而不是各说各话。

> **巡检器漏检要看两层：词表够不够，数据源对不对。**
> 上一轮修了 A 类的数据源（bridge.out → tool-calls），
> 这一轮才发现 C 类的词表还漏了「写反了」——
> 用户 00:58 那句真质疑在库里躺了 2 分钟才被 01:01 的扫描捞出来。

---

## 十五、2026-11-27 02:00 巡检轮次（工具路由的**第三层**：bot preset）

### 缺口来源

```
| 回答推脱 | 0 |
| 用户质疑 | 0 |
```

**本轮扫描 0 新增缺口。** 但对照上一轮的修复效果时，发现了一个更深的层。

### 一、上一轮改工具描述，为什么可能还是没用

01:00 轮我改了 `hades_recipe` 的 description（「怎么解锁专用」→「首选工具」），
以为 bot 下次就会用它。本轮查证时发现：**bot 还有一份更高优先级的指导 —— preset 的 system prompt**。

`C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml`（24 KB）里写着：

```
【第一件事：按问题类型选对工具（选错等于没查）】
- 问「怎么解锁 / 怎么获得 / 需要什么条件 / 怎么开」
  → **必须用 mcp__hades-kb__hades_recipe**
- 问「是什么 / 效果 / 数值 / 有什么用」
  → 用 mcp__hades-kb__hades_search          ← 数值类给了 search

【工具分工（关键）】
1. hades_recipe —— **「怎么解锁 / 怎么获得 / 需要什么条件」先用这个**
2. hades_search —— 查「是什么 / 效果 / 数值 / 台词 / 剧情」   ← 又一次

【遇到「取不到数据」时必须用 hades_source 自救】
```

**三处都把「数值」路由给了 `hades_search`**，还鼓励「取不到就翻源码自救」。
preset 是 system prompt 级别，优先级高于工具本身的 description。
所以我上一轮改描述，模型读到的第一条规则仍然是「数值 → hades_search」。

这解释了 00:43–00:59 那 16 分钟里的 20+ 次 `hades_source` 调用 ——
它不是在乱翻，它是在**严格执行 preset 的指示**。

### 二、修了什么（preset 四处）

| # | 位置 | 改动 |
|---|---|---|
| A | 第一段「按问题类型选工具」 | 「是什么 / 效果 / **数值 / 编号 / 倍率**」→ **先用 `hades_recipe`**，并列出六类典型问题（杖1特攻伤害 / 盾3特攻伤害 / 爱神特攻倍率 / 强弓手射几箭 / 火炬特技吃不吃攻速 / 盾2是哪个形态）|
| B | 「取不到数据自救」 | 改成三步顺序：**① `hades_recipe` → ② `hades_search` 换说法 → ③ 才用 `hades_source` 翻源码**；并明写「禁止在没走完前两步时说取不到」 |
| C | 【工具分工】1/2 条 | `hades_recipe` 从「解锁专用」扩成「**解锁 / 数值 / 编号 / 机制，都先用这个**」，列出四类内容；`hades_search` 收窄为「台词 / 剧情 / 原文片段」，并标注「**数值、倍率、编号、敌人参数不归它**」|
| D | 编号问题专项 | 新增：「问形态编号（盾2/盾3/剑4 是哪个）时一定要用 `hades_recipe`；`hades_entry` 只返回原文看不到编号，用它答编号问题必错」，并把上一轮的历史教训写进去 |

### 三、踩到的技术坑（值得记）

第一次改 preset 时**四处全部 0 次匹配**。原因两个：

| 坑 | 实情 |
|---|---|
| 换行符 | 文件是 **CRLF**（392 个 `\r\n`），我按 `\n` 拼的 old 字符串匹配不上 |
| 缩进 | 实际是 **6 空格**（`      - 问`）和 **8 空格**（`        → `），我写成了 7 |

修法：读原始字节 → `replace("\r\n","\n")` 处理 → 写回时再转回 CRLF，保持文件原风格。
**改 YAML 前先 `repr()` 看一眼确切缩进和换行符**，比猜快得多。

### 四、验证

```
A) YAML 语法（node js-yaml 解析）           YAML_OK entries=6 ✅
B) 七项内容校验（改到了 / 旧文案已消失）     7/7 ✅
C) 文件大小 24046 → 26029 字节，保持 CRLF    ✅
D) 备份 agent.cordis.yml.bak-routing-020103 ✅
E) 服务重启（02:02:21），四任务 Running      ✅
F) 工具可用性：tool_entry 返回盾2编号 /
   tool_recipe 返回杖1特攻数值 / 火炬条目     3/3 ✅
```

> 注：preset 改动的**实际效果**要等下一次真实对话才能验证 ——
> 本轮没有新的 @ 提问（01:05 后群里只有闲聊）。这条会留在下一轮复查。

### 五、教训

> **工具路由是三层结构，改上面一层不代表生效。**
>
> ```
> 第 1 层  工具 description     ← 01:00 轮改的
> 第 2 层  preset system prompt  ← 本轮才发现，优先级更高
> 第 3 层  模型实际调用           ← 只有真实对话能验证
> ```
> 上一轮我改完第 1 层，用 `lookup()` 测通了就以为完事 ——
> 但 `lookup()` 测的是「库能不能查到」，不是「模型会不会来查」。
> **这三层要分别验证，任何一层没通，整条链路就是断的。**

> **模型「用错工具」时，先看它被怎么教，而不是先怪它。**
> 20 次 `hades_source` 看起来像乱翻，实际是精确执行 preset 的第三条规则。
> 改 prompt 比改代码更该先做。

> **改配置文件前先 `repr()` 看字节。**
> CRLF + 6 空格缩进，我第一次全猜错了，四个替换全部 0 匹配。
> 一条 `repr(line)` 能省掉三轮试错。

> **本轮零缺口，但不等于没事可做。**
> 扫描器只扫「回答推脱 / 用户质疑」，扫不出「架构性错配」。
> 这类问题要靠对照上一轮的修复效果去发现 —— **巡检不只是看报告，还要回访自己的改动**。

---

## 十六、2026-11-27 03:00 巡检轮次（preset 改了但**没验证到生效**）

### 缺口来源

```
| 回答推脱 | 1（真新增） |
| 用户质疑 | 0 |
```

```
[18:48:20Z] 但每段具体伤害数值写在 WeaponData_Staff.lua 的武器定义里，
            我这边按标识符取不那段数字，所以给不了完整表。
```

用户问的是「杖1**攻击**数值」（不是特攻）。

### 一、补了什么（这条确实该补）

新条目 `h2_staff_attack`，把四段连击的伤害全部落库：

| 段 | 武器条目（PlayerWeapons.sjson） | 弹体（PlayerProjectiles.sjson） | 伤害 |
|---|---|---|---|
| 第 1 段 | `WeaponStaffSwing` :742 | `ProjectileStaffSwing1` :1048 | **20** |
| 第 2 段 | `WeaponStaffSwing2` :824 | `ProjectileStaffSwing2` :1112 | **25** |
| 第 3 段 | `WeaponStaffSwing3` :911 | `ProjectileStaffSwing3` :1168 | **60**（范围 240）|
| 第 4 段 | `WeaponStaffSwing5` :998 | `ProjectileSwing5` :1269 | **160 × 2 发** |

关键路径：`WeaponData_Staff.lua` 里 **没有 Damage 字段**（只挂 `InheritFrom` 和动画），
必须先拿 `Projectile = "..."` 名字，再去 `PlayerProjectiles.sjson` 查那个弹体。
bot 说「按标识符取不到」是因为它只在武器文件里找。

### 二、必须如实交代：preset 改动**没验证到生效**

02:00 轮改了 preset 的工具路由（数值→先 `hades_recipe`），本轮观察 02:48 那次真实对话：

```
18:48:08 hades_source block WeaponStaffSwing
18:48:09 hades_source block WeaponStaffSwing =
18:48:11 hades_source find  WeaponStaffSwing
18:48:13 hades_source find  WeaponStaffSwingDPS
18:48:15 hades_source extract WeaponStaffSwing::Damage
18:48:17 hades_source find  WeaponStaffSwing = {
→ 0 次 hades_recipe
```

**新 preset 那条「数值类先查 recipe」的规则，没有被执行。**

追查了三层，结论如下：

| 检查项 | 结果 |
|---|---|
| preset 文件本身 | ✅ 已改（26029 字节，02:01:03），YAML 有效 |
| 会话元数据 `agentPreset` | ✅ `hades-qa`，名字对 |
| 会话 sessionId | ⚠️ **从 06:07 用到 18:49 从未变过**，跨了 02:02 的重启 |
| `synchronizePreset` 的目标 | ❌ `C:\Users\HPCT\.dsh\.agent-presets\hades-qa\agent.cordis.yml` **不存在** |
| `DSH_HOME` 环境变量 | ❌ 未设置（所以目标是 `~/.dsh` 下） |
| `.dsh` 顶层目录 | 只有 `.anonymous-user-id, .credentials.yaml, attachments, profiles, sessions, storages` —— **没有 agent-presets / plugins** |
| 全盘 `hades-qa` 目录 | 只有 `C:\qq-bridge\dsh\agent-presets\hades-qa`（就是我改的那个）|

**`preset-sync.js:15` 的第一行是 `if (!fs.existsSync(target)) return {synced:false}`**
——目标目录不存在，所以同步函数**每次都直接返回，一次都没写过**。

那么 DSH 到底从哪读 `hades-qa` 的 prompt，本轮**没有定位到**。
可能性：DSH 内置了 preset 注册表、或通过 API 传入、或读 `profiles/` 下的配置。
**这条留着下轮查，本轮不下结论。**

### 三、另一个漏检（已修）

18:48 那条第一次扫描**没报出来**——因为回复里写的是「取不**那段数字**」，
而 `GIVEUP` 词表里只有「取不到」，「取不」不是它的子串匹配。

已补：`"取不", "拿不到", "查不出", "说不准", "对不上号"`。

副作用：`words` 列表变化导致 `make_key` 变化，6 条历史项按新 key 重报了一次。
已按既有结论重新记账（台账 21 → 28 条），重跑确认 0 新增。

### 四、验证

```
A) h2_staff_attack × 4 种问法（杖1攻击数值/杖1普攻/杖平A伤害/ProjectileStaffSwing1） ✅
B) tool_recipe 输出完整（1764 字，含 160 与「四段」）                                  ✅
C) 回归 6 项（杖1特攻/盾2/双重祝福/火炬特攻/强弓手/WeaponStaffSwing 精确 ID）           ✅
D) 新 GIVEUP 词表能抓「取不那段数字」                                                  ✅
E) 重跑扫描：0 新增 / 已处理跳过 20                                                    ✅
F) 服务重启，四任务 Running，token 刷新                                                ✅
```

### 五、教训

> **「改了配置」不等于「配置生效」。这中间至少还有一层加载路径要验证。**

02:00 轮我改完 preset，做的是「YAML 能解析 + 内容写对了 + 服务重启了」——
这三项全过，但它**不代表 DSH 读的是这个文件**。
本轮才发现 `synchronizePreset` 的目标目录根本不存在，同步从未执行。

**验证配置生效，唯一可信的证据是「行为变了」，不是「文件改了」。**

> **同一个问题连着两轮都没解决，说明分析层次错了。**
> 01:00 轮我以为是工具描述，改描述；02:00 轮以为是 preset，改 preset；
> 03:00 轮发现连 preset 都没被读。
> 每轮都在「上一层」努力，从没验证过「这一层的东西到底有没有被加载」。
> **下次遇到「改了没用」，第一步应该是拿证据证明「它在被读」，而不是继续往上改。**

> **keyword 检测要覆盖口语变形。**
> 「取不到」→「取不那段」，「查不到」→「查不出来」，「给不出」→「给不了」。
> 中文的补语变化太多，词表按词组而不是按固定短语写，或者干脆用正则 `取不[到出]?`。

> **词表扩容会改变 make_key，导致历史项重报。**
> 记账 key 里带了 `words`，词表一变全部失配。
> 更稳的做法是 key 只依赖「时间戳 + 内容摘要」，不依赖命中的词。

---

## 十七、2026-11-27 04:00 巡检轮次（**找到 preset 真正的加载链路**）

### 缺口来源

```
| 回答推脱 | 1 |
```
```
[03:59:42 / 04:00:28] 喂狗食物的出现规律资料库里真没有…
```

### 一、上一轮遗留的问题解决了：preset 有三段链路

上一轮我改了「源文件」却不知道 DSH 读的是另一份，本轮把整条链路挖清了：

```
① 源（人改这里）
   C:\qq-bridge\dsh\agent-presets\hades-qa\{preset.yml, agent.cordis.yml}
        ↓  node scripts/build-agent-preset-patches.mjs
② 产物
   C:\qq-bridge\plugins\qq-agent-presets\presets\hades-qa.patch.yml
        ↓  手动复制（两个 qq-agent-presets 都是普通目录，不是 junction）
③ DSH 实际读取
   C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\presets\hades-qa.patch.yml
```

**两个致命点，卡住了前面两轮的所有努力**：

| 坑 | 实情 |
|---|---|
| 生成器不认它 | `build-agent-preset-patches.mjs` 第 27 行 `PRESETS = ['qq-chat', 'qq-chat-v2']` —— **hades-qa 不在列表里**，跑脚本也不会生成它的 patch |
| 目录不是链接 | 两个 `qq-agent-presets` 都是 `Attributes=Directory`、`LinkType=` 为空 —— **普通目录，不是 junction**，产物不会自动流到 DSH |

结果：`hades-qa.patch.yml` 停在 **11-25 13:28**（9540 字节），比我们所有修改都早。
这就是为什么 01:00 改工具描述、02:00 改 preset，bot 两次都没变 —— **它读的是一份 11-25 的旧 prompt**。

### 二、修了什么

| # | 改动 | 验证 |
|---|---|---|
| 1 | `PRESETS` 加上 `'hades-qa'` | 跑生成器输出：`· 已是最新 qq-chat` / `· 已是最新 qq-chat-v2` / `✓ 已生成 hades-qa` —— **另外两个没被动** |
| 2 | 生成新 patch | 9540 → **26255 字节**，含「数值、倍率、形态编号」「按顺序试完这三步」「问形态编号」「数值不归 search」；旧文案「怎么解锁…先用这个」已消失 |
| 3 | 同步到 DSH 读取位置 | 复制后 sha 一致（a800c55bc066），旧版备份为 `.bak-presetsync-040117` |
| 4 | 重启 DSH | 四任务 Running |

> 注：上一轮我把「首选工具」记成 preset 里的词，其实那是 **MCP 工具描述**（`hades_kb_mcp.py`）里的。
> preset 里正确的新词是「数值、倍率、形态编号」等 —— 本轮已确认它们在产物里。

### 三、本轮还补了一条库条目

`h1_cerberus_treat` —— 冥府狗粮：

- **能确认**：`CerberusTreat`，`ConditionalItemData.lua:4013`，`ActivateNames = { "HouseCerberusTreats01" }`
- **确认没有**：出现规律。`LootData.lua` / `RoomData.lua` / `EncounterData.lua` / `Interactables.lua` 全无喂狗相关；
  全 hades1 Scripts 里 `Cerberus` + `Treat/Food/Snack/Feed` 只在上面那一处命中；
  中文文本「狗粮/喂狗/投喂」**零命中**（是玩家口语）

所以 bot 说「查不到规律」是对的，条目里把「扫过哪些文件」写清楚了。

### 四、踩到的两个技术坑

| 坑 | 现象 | 修法 |
|---|---|---|
| `_work/struct.py` 劫持标准库 | `import hades_kb_mcp` 报 `ValueError: I/O operation on closed file`，堆栈指向我自己的 struct.py | 重命名为 `.bak-stdlib-conflict-*`；顺带扫了 `_work` 下所有与标准库同名的 .py，只有这一个 |
| python 字符串格式化吞 tuple | `"%s" % (s if s else "不存在")` 当 s 是 tuple 时报 `not all arguments converted` | 先 `str()` 再喂 |

### 五、验证

```
A) 生成器：hades-qa ✓ 已生成，qq-chat / qq-chat-v2 · 已是最新（未被动）      ✅
B) 产物 YAML 合法（node js-yaml）：YAML_OK rows=1                            ✅
C) 产物含 5 条新规则、旧文案 2 条均已消失                                     ✅
D) 产物与 DSH 读取位置 sha 一致（a800c55bc066）                              ✅
E) h1_cerberus_treat × 4 种问法 + 回归 6 项                                  ✅
F) 重跑扫描：0 新增 / 已处理跳过 22                                          ✅
G) 四任务 Running，token 刷新                                                ✅
```

### 六、教训

> **「改了源文件」和「改了系统读的东西」之间，可能隔着一次构建 + 一次搬运。**
>
> 这三轮的轨迹：
> - 01:00 改工具 description（对，但被 preset 覆盖）
> - 02:00 改 preset 源文件（对，但没生成、没同步）
> - 03:00 发现同步目标不存在，但没找到 DSH 到底读哪
> - **04:00 才找到：源 → 构建产物 → 另一个目录**
>
> 每次我都验证了「改的地方对不对」，却**没验证过「系统读的是不是这一份」**。
> 判断方法其实很简单：**改完之后 grep 一下 DSH 真正加载的文件，看新词在不在**。
> 这个动作应该在第一轮就做。

> **生成器自己的输入清单也要检查。**
> `PRESETS = ['qq-chat','qq-chat-v2']` —— 一行数组，quietly 把 hades-qa 排除在外。
> 跑 `node build.js` 看到「Done」就以为全生成了，其实它只生成了它认识的那两个。

> **两个同名目录，先确认是链接还是副本。**
> `os.path.islink` / PowerShell 的 `LinkType` 一眼就能看。
> 我前面假设了「node_modules 里的应该是 junction」，实际是两份实体目录，各自演进。

> **工具目录不要放与标准库同名的文件。**
> `struct.py` 让 `import struct` 拿到我的脚本，报了一个完全无关的错。
> 临时脚本要么放独立目录，要么统一加前缀（如 `probe_*.py`）。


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
| `tools/fill_costs.py` | 解析 `WorldUpgradeData.lua` / `WeaponShopData.lua` 的 `Cost` 表（按 `\tName =` 切块 + 大括号配对取表体），生成覆盖条目 | **97 条**（55 世界升级 + 42 形态） |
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

### 八、附带修掉一个服务隐患：QqBridge 重启会撞锁

排查服务状态时发现 `QqBridge = Ready`（不是 Running），`LastTaskResult=2`。

查清后**服务其实是好的**：

```
state/bridge.lock 内容 = "159724"
进程 159724 启动于 11:49:43（与锁 mtime 一致）
端口 3001（OneBot）/ 3100（控制台，PID 159724）都在 LISTENING
qq-activity.log 11:51 仍有活动
```

**根因**：`restart-hades.ps1` 杀进程后没清 `bridge.lock`，
下一次启动时新实例看到锁就退出（日志：`已有实例在运行（锁文件 …）`），
于是任务状态停在 Ready、`LastTaskResult=2`，而真正的 bridge 进程还活着。

**影响**：当前服务不受影响，但任务状态 Ready 意味着 bridge 真挂掉时，
计划任务不会自动拉起来。

**修法**：给 `restart-hades.ps1` 加 STEP 2b —— 杀进程后检查锁里的 PID：

```powershell
$lockPid = (Get-Content $lock -Raw).Trim()
$alive = [bool](Get-Process -Id ([int]$lockPid) -ErrorAction SilentlyContinue)
if ($alive) { 保留锁 } else { 删除锁 }
```

只删「PID 已死」的锁，不会误删活实例的锁。脚本保持 ASCII-only（实测 0 个非 ASCII 字符）。