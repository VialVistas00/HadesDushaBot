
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
