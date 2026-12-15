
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
