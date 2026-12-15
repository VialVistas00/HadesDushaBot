# Hades 知识库缺口巡检 · 2026-11-27T05:03:54

扫描窗口：2026-10-28T05:03:54 之后（全量）

## 汇总

| 类型 | 数量 |
|---|---|
| **重复推脱（同一主题 ≥2 次）** | **3** |
| 回答推脱（其中硬推脱 17） | 26 |
| 用户质疑 | 2 |
| 配方未命中后改查 search | 15 |
| 库内条目缺数值 | 178 |
| 人格信号 | 正常（5/10 条带杜莎语气） |

## 〇、重复推脱（最高优先级：用户反复问，我们反复答不上来）

### `TemporaryBoonRarityTrait`  ×2
出现时间：2026-11-26T09:07:18.416Z、2026-11-26T11:34:04.351Z
```
阿里阿德涅的纱线：资料库里只给了机制描述「你见到的下一个神赐祝福会提升稀有度」（TemporaryBoonRarityTrait），具体提升多少、是普通→稀有还是稀有→史诗，原文里没写数值，我给不出准确数字。这种量化数据得靠实测或社区整理，我不瞎编。
```
→ 处理：进源码把这件事查到底（`hades_source` 的 block/extract/trace），查实后写成 `data/*.json` 条目，别再让下一轮重复推脱。

### `AddSuperRarityBoost`  ×2
出现时间：2026-11-26T11:41:40.402Z、2026-11-26T11:55:47.193Z
```
这次翻到代码层了：纱线触发的是 AddSuperRarityBoost()（Interactables.lua:658），也就是给下一个祝福提一档稀有度。但具体数值——比如稀有这一档比普通高多少百分比——是写在 TraitScripts.lua:2379 附近那个函数里，我这边取不到那段的完整实现，所以还是给不出数字。能确认的就是「提一档稀有度」这个效果本身，量化数值资料库缺失。
```
→ 处理：进源码把这件事查到底（`hades_source` 的 block/extract/trace），查实后写成 `data/*.json` 条目，别再让下一轮重复推脱。

### `ClearedCerberus`  ×2
出现时间：2026-11-26T19:59:42.179Z、2026-11-26T20:00:28.130Z
```
第四层「狗粮」的规律资料库里查不到——刻耳柏洛斯相关的条目只到「吃饱了/喂食/狼吞虎咽」这类结果标题（ClearedCerberus 系列），没写出现规律。你是指冥河里捡的那种喂狗的东西吧？如果指的是别的东西，说清楚我再查。
```
→ 处理：进源码把这件事查到底（`hades_source` 的 block/extract/trace），查实后写成 `data/*.json` 条目，别再让下一轮重复推脱。

## 一、机器人答不上来（按严重度排）

### 2026-11-26T06:07:39.337Z  `group:433850751`  （硬）
命中词：没对上号
```
「伴偶炸老爹」这个说法我没对上号，资料库里伴偶机制只有两类：送礼换伴偶（UnknownLegendaryAward：给某人送礼获得对应伴偶），以及各个伴偶各自的来历，没看到「炸」这种触发条件的条目。你是指哪个伴偶、什么场景下炸？说具体点我再查。
```

### 2026-11-26T09:03:16.170Z  `group:433850751`  （硬）
命中词：查不到
```
两问一起。三头犬那个：资料库只收游戏内文本和机制，不收版本改动历史，所以「追逐战删没删」查不到，我不乱猜。能确认的是二代三头犬还在（InfestedCerberus / BossInfestedCerberus02 这些条目都在）。至于我和水仙花平原的蛇发女妖——图鉴里我只被写成「尽职的蛇发女妖」（Duty-Bound Gorgon），库里有没写我跟她们有什么亲戚或组织关系，大概率就是同类而已，别脑补太多。
```

### 2026-11-26T09:07:18.416Z  `group:433850751`  （硬）
命中词：原文里没写、给不出
```
阿里阿德涅的纱线：资料库里只给了机制描述「你见到的下一个神赐祝福会提升稀有度」（TemporaryBoonRarityTrait），具体提升多少、是普通→稀有还是稀有→史诗，原文里没写数值，我给不出准确数字。这种量化数据得靠实测或社区整理，我不瞎编。
```

### 2026-11-26T10:33:40.706Z  `group:433850751`  （硬）
命中词：资料库里没、没对上号
```
先回闹钟：说得没错，我就是清洁工，图鉴里写「尽职的蛇发女妖」，干的活就是打扫大厅、图书室、烛台、门把手……（Dusa_0009）。马头我没对上号，资料库里没找到这个角色，是不是指别的游戏或者别称？你说清楚我再查。
```

### 2026-11-26T11:34:04.351Z  `group:433850751`  （硬）
命中词：给不出、没有统一数字
```
又翻了一遍，还是没找到具体数值：游戏原文对纱线只写了「你见到的下一个神赐祝福会提升稀有度」（TemporaryBoonRarityTrait），没有百分比或档位对照的写法。稀有度本身是普通/稀有/史诗/英雄这几档（Rarity 条目），提升一档对应的实际数值每个祝福都不一样，库里没有统一数字。所以这题我给不出准确数，只能确认「提升稀有度」这个机制。
```

### 2026-11-26T11:41:40.402Z  `group:433850751`  （硬）
命中词：资料库缺、给不出、取不到
```
这次翻到代码层了：纱线触发的是 AddSuperRarityBoost()（Interactables.lua:658），也就是给下一个祝福提一档稀有度。但具体数值——比如稀有这一档比普通高多少百分比——是写在 TraitScripts.lua:2379 附近那个函数里，我这边取不到那段的完整实现，所以还是给不出数字。能确认的就是「提一档稀有度」这个效果本身，量化数值资料库缺失。
```

### 2026-11-26T11:55:47.193Z  `group:433850751`  （硬）
命中词：给不出、取不到
```
宰吧，但我还是不能在库里编数字。这题翻了五次：纱线的效果确认是「下一个祝福提一档稀有度」（AddSuperRarityBoost，Interactables.lua:658），可具体倍率写在那段实现里，我这边取不到，LootData:8172/8184 那几处也只带出来 CoopNet 的补丁代码。资料库在这个数值上就是缺的，我给不出准确数，最多只能说「提一档」。
```

### 2026-11-26T12:07:40.618Z  `group:433850751`  （硬）
命中词：给不出、取不到
```
爱神特攻是「心碎乱舞」（AphroditeSecondaryTrait），原文只写「特殊攻击伤害：{数值}」，真正的数字在 TraitData.lua:8114 那个 RarityLevels 表里。我按标识符和检索都取不到那段表的具体数值，所以「纱线让它从普通档提到稀有档、伤害涨多少」这个数，目前还是给不出。不是我绕圈子，是这块数据在我这边的库里就是取不到。
```

### 2026-11-26T13:36:37.082Z  `group:433850751`  （硬）
命中词：没对上号
```
「黑弓」这个叫法我在库里没对上号——厄瑞玻斯（Erebus）在资料库里是一个挑战区域（Challenge/Erebus Gatekeeper），没有它单独刷「黑弓」的条目。你说的黑弓是某个弓形态（扎格列欧斯、喀戎、罗摩之类的昵称），还是厄瑞玻斯里的某个敌人？说清楚我再查。
```

### 2026-11-26T13:37:49.049Z  `group:433850751`  （硬）
命中词：给不出、取不到
```
强弓手的 ID 找到了：ShadeBowUnit（英文名 Strongbow），是至福乐土的敌人，出场遭遇 ShadeBowUnitIntro 一次刷 2 个（EncounterData.lua:2575）。但「一次射几箭」的具体射击模式在 EnemyData 的攻击定义里，我取不到那段，给不出箭数。你要是能描述一下它射起来是什么样（比如扇面几箭、间隔多久），我帮你对对是哪个射击模板。
```

### 2026-11-26T13:51:00.265Z  `group:433850751`  （硬）
命中词：给不出
```
这个资料库给不出具体岁数。能确认的只有墨利诺厄是在哈迪斯被克罗诺斯夺走前不久才出生的（CodexData_Hades_01：她出生后不多久父亲就被泰坦夺走了），扎格列欧斯那边没写明确年龄，所以差几岁没有官方数字，我不瞎猜。
```

### 2026-11-26T14:50:47.191Z  `group:433850751`  （硬）
命中词：给不出、取不到
```
查了几轮没找到杖1（女巫之杖扎格列欧斯形态）特攻的伤害类型标注——二代的伤害类型字段是 DamageType，但杖特攻那段的定义我取不到，所以「算物理还是特效」我给不出准话。能确认的是它打的是法术弹体、不是近战物理挥砍。你要确切答案得看游戏里的属性面板显示。
```

## 二、用户质疑（优先级最高）

- [23:22:52] group:958971920 [reserved2] 消息已入未读：影之刃0能跟仁王一行就不错了
- [00:58:38] group:433850751 [reserved2] 消息已入未读：@你 盾3盾2写反了

## 三、配方未命中

- 2026-11-26T14:14:01 `group:433850751`
  - recipe: {"game":"hades1","query":"矛 第二形态 阿喀琉斯"}
  - 随后 search: {"game":"hades2","limit":10,"query":"Boss房间 伴偶 不能召唤 禁用 Ally 召唤 限制 Hades 战"}
- 2026-11-26T14:14:02 `group:433850751`
  - recipe: {"game":"hades1","query":"AchillesAspect 阿喀琉斯形态 矛"}
  - 随后 search: {"game":"hades1","limit":10,"query":"矛 形态 Aspect 扎格列欧斯 阿喀琉斯 哈迪斯 关羽 顺序"}
- 2026-11-27T04:30:13 `group:958971920`
  - recipe: {"query":"双重祝福为什么不能出现在双神房","game":"hades1"}
  - 随后 search: {"game":"hades1","query":"Duo boon 双神房 不能出双重祝福 DuoExclusion","limit":8}
- 2026-11-27T04:30:13 `group:958971920`
  - recipe: {"game":"hades1","query":"双重祝福 Duo 生成条件 双神房"}
  - 随后 search: {"game":"hades1","query":"Duo boon 双神房 不能出双重祝福 DuoExclusion","limit":8}
- 2026-11-27T04:32:29 `group:958971920`
  - recipe: {"game":"hades2","query":"美狄亚祝福 Medea"}
  - 随后 search: {"game":"hades2","limit":10,"query":"Medea 美狄亚 祝福 boon 交集"}
- 2026-11-27T04:32:32 `group:958971920`
  - recipe: {"game":"hades2","query":"美狄亚 解锁 遇到 对话 信物"}
  - 随后 search: {"game":"hades2","limit":10,"query":"Medea keepsake boon MedeaBoon 暗影女巫 美狄亚的祝福"}
- 2026-11-27T04:49:53 `group:433850751`
  - recipe: {"game":"hades2","query":"提丰 打法 击败"}
  - 随后 search: {"game":"hades2","limit":8,"query":"提丰 Typhoon 最终boss 二阶段 机制"}
- 2026-11-27T04:49:56 `group:433850751`
  - recipe: {"game":"hades2","query":"提丰 敌人 血量 阶段"}
  - 随后 search: {"game":"hades1","limit":8,"query":"命运三女神 Fates 找 出现 房间"}
- 2026-11-27T04:50:36 `group:433850751`
  - recipe: {"game":"hades1","query":"命运三女神 怎么找 出现"}
  - 随后 search: {"game":"hades1","limit":8,"query":"命运三女神 Fates 找 出现 房间"}
- 2026-11-27T04:50:38 `group:433850751`
  - recipe: {"game":"hades1","query":"混沌之门 怎么开"}
  - 随后 search: {"game":"hades1","limit":6,"query":"混沌之门 Chaos Gate 开启"}

## 四、库内条目缺数值

- hades2 / DaggerHomingThrowAspect 「潘形态」：通篇无数字
- hades2 / PlantIShaderot 「糜影草」：通篇无数字
- hades2 / DaggerTripleAspect 「摩莉甘形态」：通篇无数字
- hades2 / OreOIron 「铁矿」：通篇无数字
- hades2 / TorchDetonateAspect 「摩罗斯形态」：通篇无数字
- hades2 / MixerHBoss 「泪珠」：通篇无数字
- hades2 / TorchSprintRecallAspect 「厄俄斯形态」：通篇无数字
- hades2 / TorchAutofireAspect 「苏帕伊形态」：通篇无数字
- hades2 / OreIMarble 「大理石」：通篇无数字
- hades2 / AxeArmCastAspect 「卡戎形态」：通篇无数字
- hades2 / AxePerfectCriticalAspect 「塔纳托斯形态」：通篇无数字
- hades2 / AxeRallyAspect 「涅伽尔形态」：通篇无数字
- hades2 / OreQScales 「蛇鳞」：通篇无数字
- hades2 / LobCloseAttackAspect 「美狄亚形态」：通篇无数字
- hades2 / LobImpulseAspect 「珀尔塞福涅形态」：通篇无数字
- hades2 / PlantIPoppy 「罂粟」：通篇无数字
- hades2 / LobGunAspect 「海拉形态」：通篇无数字
- hades2 / OrePAdamant 「精金」：通篇无数字
- hades2 / SuitMarkCritAspect 「倪克斯形态」：通篇无数字
- hades2 / OreChaosProtoplasm 「混沌质」：通篇无数字
- hades2 / SuitHexAspect 「塞勒涅形态」：通篇无数字
- hades2 / CardUpgradePoints 「月尘」：通篇无数字
- hades2 / SuitComboAspect 「湿婆形态」：通篇无数字
- hades2 / WeaponPointsRare 「梦魇」：通篇无数字
- hades2 / BaseStaffAspect2 「墨利诺厄形态 强化 2 级」：通篇无数字
