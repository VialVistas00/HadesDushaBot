# 解锁配方系统（recipe）

解决"X 怎么解锁"这类**跨文件**问题。看一个具体例子：

## 问题

群里问「矛的第四形态怎么解锁」。

改造前机器人答：
> 解锁步骤资料库里没查到原文，不敢瞎编，只记得似乎跟阿喀琉斯有关。

改造后：
> 矛的第四形态是关羽形态，找阿喀琉斯解锁：条件是①打败哈迪斯并回过冥府大厅②承包商处买过「委托日志」③全武器已解锁的形态总数≥5个（任意武器都算）。都满足后多找阿喀琉斯聊天，他会主动提起关羽的矛，触发对话后去武器架解锁就行（记得留泰坦之血）。
> 出处：Hades I · Scripts/WeaponUpgradeData.lua:86-101、NPCData.lua:7510

## 为什么单靠检索做不到

答案散在**两张表的三层嵌套**里：

```
WeaponUpgradeData.lua   (第 86-101 行)
  SpearWeapon[4].GameStateRequirements
    RequiredTextLines = { "AchillesRevealsGuanYuAspect01" }     ← 只说了"要这个对话"
                ↓ 但"这个对话又要什么" 检索查不到
NPCData.lua             (第 7510 行)
  NPC_Achilles_01.InteractTextLineSets.AchillesRevealsGuanYuAspect01
    RequiredCosmetics     = { "QuestLog" }                       ← 承包商买委托日志
    RequiredScreenViewed  = "WeaponUpgradeScreen"                ← 打开过武器形态界面
    RequiredMinUnlockedWeaponEnchantments = 5                    ← 已解锁 5 个形态
    RequiredSeenRooms     = { "D_Boss01" }                       ← 去过冥府大厅
    RequiredAnyTextLines  = { "AchillesMiscMeeting02", ... }      ← 要先聊过这些
```

`hades_search` 只能查到第一层（"需要某对话"），查不到第二层追问。这就是它只能说"跟阿喀琉斯有关"的原因。

## 怎么做的

### 1. 从源码抽条件边（`build_unlock_graph.py`）

用**基于缩进**的提取器（不用完整 Lua 解析器）：Hades 脚本是 Tidy 格式化的，缩进层 = 嵌套层，按缩进识别条目边界又快又稳。

抽取的字段（共 26 种 `Required*`）：

| 字段 | 含义 |
|---|---|
| `RequiredTextLines` / `RequiredAnyTextLines` | 要听过的对话（任一 / 全部） |
| `RequiredFalseTextLines` | 必须**还没**看过的对话 |
| `RequiredSeenRooms` / `RequiredRoom` | 去过的房间 |
| `RequiredCosmetics` / `RequiredNumCosmeticsMin` | 承包商设施 |
| `RequiredMinUnlockedWeaponEnchantments` | 已解锁形态数 |
| `RequiredMinCompletedRuns` | 通关次数 |
| `RequiredScreenViewed` | 打开过的界面 |
| `RequiredTrueFlags` | 剧情标记 |
| … | |

### 2. 本地预生成静态配方（`gen_recipes.py`）

**关键设计：重活全在本地做，服务器零计算。**

服务器只有 1.6GB 内存、可用约 300MB。曾在服务器上跑"加载 515MB 索引 + 递归展开"直接把内存打爆、整机 SSH 失联。所以：

- 本地一次性把所有形态的解锁链算完
- 输出 `index/recipe_lib.json`（**16KB**）
- 服务器只按名字查这个 JSON，单次查询约 6MB 内存

### 3. 查询层（`recipe_lookup.py`）

支持口语化问法：

| 问法 | 命中 |
|---|---|
| `关羽形态` | ✅ 标题匹配 |
| `矛的第四形态` | ✅ 武器 + 序号 |
| `关羽怎么解锁` | ✅ 角色关键词 |
| `SpearSpinTravel` | ✅ 英文 Id |

### 4. MCP 工具（`hades_recipe`）

暴露为 `mcp__hades-kb__hades_recipe`。persona 里明确写了工具分工：

> **解锁类问题先用 hades_recipe**，不要只用 hades_search——后者只能查到"需要某个对话"，查不到那对话自己需要什么前置。

## 覆盖范围

两作全部**有解锁条件**的武器形态（Hades I 共 6 个，每个武器的第 4 形态）：

| 形态 | 武器 | Trait Id |
|---|---|---|
| 亚瑟形态 | 冥河之剑 | SwordConsecrationTrait |
| 关羽形态 | 永恒之矛 | SpearSpinTravel |
| 路西法形态 | 伊格尼斯炮 | GunLoadedGrenadeTrait |
| 罗摩形态 | 月石之弓 | BowBondTrait |
| 贝奥武夫形态 | 埃癸斯之盾 | ShieldLoadAmmoTrait |
| 吉尔伽美什形态 | 马尔丰之拳 | FistDetonateTrait |

## 重建流程

游戏更新或要加新类型时：

```powershell
# 1. 本地：从服务器拉脚本（服务器内存不够跑解析）
scp -r root@120.26.192.161:/opt/hades-kb/raw/hades1/Scripts <本地>/_probe/scripts/hades1
scp -r root@120.26.192.161:/opt/hades-kb/raw/hades2/Scripts <本地>/_probe/scripts/hades2

# 2. 本地：抽条件边 + 生成配方
$env:HADES_RAW="<本地>/_probe/scripts"
python hades-kb/tools/build_unlock_graph.py
python hades-kb/tools/gen_recipes.py

# 3. 上传（只传 16KB 的 json + 脚本）
scp hades-kb/index/recipe_lib.json root@120.26.192.161:/opt/hades-kb/index/
scp hades-kb/tools/recipe_lookup.py root@120.26.192.161:/opt/hades-kb/tools/
scp hades-kb/tools/hades_kb_mcp.py root@120.26.192.161:/opt/hades-kb/tools/

# 4. 重启（让 DSH 重新拉起 MCP）
ssh root@... "systemctl restart dsh-web && systemctl restart qq-bridge"
```

## 已知边界

- 目前只覆盖**武器形态**。商店解锁、虚空之镜升级、成就的解锁链还没做（`ConditionalItemData` / `MetaUpgradeData` 里有对应数据，可用同一套方法扩展）。
- Hades II 的形态条件是新的 `Path`/`IsAny`/`HasAll` 语法（在 `WeaponShopData.lua`、`TraitData_Aspect.lua`），需要单独写提取器。
- "泰坦之血"这类**玩家端常识**不在源码里（源码只有 `Costs = {3,3,3,3,3}` 这样的数值），模型是从游戏常识补的，属于合理补充。
