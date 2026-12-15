# 每小时自我优化巡检

## 任务信息

| 项 | 值 |
|---|---|
| 任务 ID | `schedule-b9e40c06-d94c-4f2a-bef6-45e70aad9065` |
| 频率 | 每小时整点（Asia/Shanghai） |
| 目标 | 每次新建会话（`new_once`），互不干扰 |
| 巡检脚本 | `hades-kb/tools/scan_gaps.py` |
| 状态 | active（2026-11-27 04:52 更新并恢复） |

---

## 一、这一版改了什么（2026-11-27）

换了杜莎人格 + 上混合检索之后，旧版巡检**全线失效**，这一版是重写。

### 1. 数据源错了

旧版扫 `C:\qq-bridge\logs\bridge.out` 里的「AI 内部输出」——**那是思考过程，不是发出去的话**。
机器人真正发到群里的文本在：

```
C:\qq-bridge\state\tool-calls.jsonl
  → type == "call"
  → tool == "mcp__onebot__qq_send_message"
  → args.messages = 实际发出的正文
```

### 2. 推脱词表过时

旧词表是给「资料库查询员」写的（`原文里没写` / `资料库里没` / `给不出`）。
杜莎说的是 `账册上没记` / `没对号` / `我再翻一页` / `说不准`。

现在两套词并存：旧口吻保留（防回退），杜莎口吻为主。
硬推脱（`查不到` / `账册里没` / `真不知道` …）单独标记，排在报告最前面。

### 3. D 类一直是死代码

旧版查 `kind == "数值数据"`，但 `recipe_lib.json` 里**根本没有这个 kind**。
实际分类是：商店/条件道具、图鉴、武器/形态商店、虚空之镜升级、资源、赏金、世界升级、成就、赠礼/信物、消耗品、武器形态、使魔。

另外旧版读 `r["answer"]` 字段——recipe_lib 里也没有 `answer`，只有 `description` / `flat` / `steps`。
两处都错，导致「库内数值条目缺数字」这类**从来没跑出过任何东西**。

现在改查 `description + flat + steps` 里有没有数字，且只取前 10 条进待办（这类需要人工判断）。

---

## 二、现在查四类 + 两个新增

### 〇、重复推脱（新增，最高优先级）

同一个条目 Id / 函数名在同一批里被推脱 **≥2 次** = 用户反复问、机器人反复答不上来。
这是最该立刻补的缺口。

聚类方式：每条消息只取一个「主锚点」（最长的那串 `[A-Z][A-Za-z0-9_]{5,}`），
避免同一条消息因为含多个 Id 而在报告里出现三遍。

首轮实测抓到：

```
TemporaryBoonRarityTrait  ×2   ← 阿里阿德涅纱线提升多少（09:07、11:34）
AddSuperRarityBoost       ×2   ← 同一问题的代码层追问（11:41、11:55）
ClearedCerberus           ×2   ← 第四层「狗粮」出现规律
```

### 一、回答推脱

按严重度排序，标「（硬）」的优先。

### 二、用户质疑

`不对 / 错了 / 弄混 / 你确定 / 真的假的` 这类。这一类说明**之前答错了**，优先级仅次于重复推脱。

### 三、配方未命中

旧版判断 `hades_recipe` 返回「没有找到」——但 `tool-calls.jsonl` 的 result 记录里
**只有 ok 布尔，没有返回内容**，所以这条也是死的。

新版改用启发式：同一次会话里，`hades_recipe` 之后 90 秒内又调了 `hades_search`
→ 说明 recipe 没查到、退而求其次。

### 四、库内条目缺数值

见上文修正。

### 五、人格信号（新增）

从最近 10 条发出的消息里统计：

- **杜莎标志**：`殿下` / `呃…` / `账册` / `我翻` / `我查着了` / `包在我` …
- **旧口吻标志**：`根据资料库` / `我检索到` / `按代码看` / `这个查过原文` …

杜莎比例 < 50% 且出现旧口吻 → 报「人格可能没挂上」。
这一条就是 2026-11-27 那次事故的产线检测器（当时 79 条发言只有 6 条是杜莎口吻）。

---

## 三、增量扫描

`_work/.last_scan` 记录上次巡检时刻，默认只扫这之后的新记录。
否则每小时都会把同一批老问题重报一遍。

- 默认：增量
- 手动全量排查：`python scan_gaps.py --full`

`qq-activity.log` 只有 `[HH:MM:SS]` 没有日期，用「今天此刻回推、超过 now 就减一天」处理跨零点。

---

## 四、产物

```
D:\hades-kb\_work\gaps_report.md    人类可读汇总 + 明细（按优先级分节）
D:\hades-kb\_work\gaps_todo.json    机器可读待办
D:\hades-kb\_work\.last_scan        增量水位
```

---

## 五、每轮任务做的五步

1. **拉报告** —— VM 上跑 `scan_gaps.py`，scp 回本地，python utf-8 打印（PowerShell 直接 cat 会乱码）
2. **按优先级处理** —— 重复推脱 > 用户质疑 > 回答推脱 > 配方未命中 > 库缺 > 人格检查
3. **合并验证** —— `merge_faq.py` 后必须实测 `recipe_lookup.lookup()`，至少 3 种问法
4. **只重启 8137** —— `schtasks /end|/run /tn HadesKB`
5. **记录** —— 追加到 `KB_METHODOLOGY.md`

### ⚠️ 第 4 步的铁律

**禁止重启 DSH（DeepSeek Harness）或 bridge.js。**

- DSH 用 `schtasks /ru SYSTEM` 重启时，`DSH_HOME` 会解析成
  `C:\Windows\system32\config\systemprofile\.dsh`，读不到 `C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml`，
  `preset hades-qa` 直接消失，桥接报「拒绝回退到 DSH 默认 preset」，机器人无法创建会话；
- `dsh web` 每次重启都换 token，手填的 `dsh.authToken` 会让 bridge 永久 401。

只有 8137 那一个服务允许重启。

---

## 六、手动执行

```powershell
$key = "$env:USERPROFILE\.ssh\hades_kb_ed25519"
$h = "HPCT@192.168.122.129"
ssh -i $key $h "C:\Users\HPCT\tools\python\python.exe D:\hades-kb\tools\scan_gaps.py"
scp -i $key "${h}:D:/hades-kb/_work/gaps_report.md" .\_work\
```

改频率：`schedule_edit id=schedule-b9e40c06-... action=update rrule="..."`
暂停 / 恢复：`schedule_edit action=update active=false/true`

---

## 七、写进任务的教训（防止重犯）

> 找到定义后**必须追到它的实际调用点**，不能看到一个相关字段就当答案。
> 教训：`RarityBonus` 被误当成稀有度提升数值，实际走
> `AddSuperRarityBoost` → `GetUpgradedRarity` 映射表。

> 用户质疑时，要检查**是否还有同类错误**。
> 例如盾2/盾3混了，就把 24 个形态全量核对一遍，而不是只改那一条。

> 数据确实不存在时，`answer` 里要写**清扫过哪些文件**，
> 而不是简单说「查不到」。

> **换人格 / 换检索之后，第一件事是回来检查巡检还准不准。**
> 词表、数据源、字段名全都会跟着失效，而且失效是静默的——
> 巡检照样每小时跑，照样输出「本轮无缺口」。
