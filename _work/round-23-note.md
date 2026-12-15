
---

## 十三、2026-11-26 23:00 巡检轮次（hades2 杖特攻 + 双重祝福）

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
