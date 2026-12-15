# Hades 机器人部署文档

部署位置：Windows 虚拟机 `DESKTOP-H224ML6`（Tailscale 内网 `192.168.122.129`，账号 `HPCT`）。

---

## 一、当前行为规则

| 条件 | 行为 |
|---|---|
| 群里有人 **@ 机器人**，且问的是 Hades / Hades II 相关内容 | 查资料库后回答 |
| 群里有人 @ 机器人，但问的是别的游戏 / 闲聊 | 回一句「我只负责查 Hades 资料」 |
| **没人 @ 机器人** | 完全沉默，一个字都不发 |
| 没被 @ 但提到 Hades 关键词 | 也沉默（只认 @） |
| 图片 / 表情包 / 视频 | 不回应 |

规则实现在两处：

1. **桥接层**（`config.json` 的 `socialV2.wake`）—— 决定什么时候唤醒 agent
2. **人格层**（`dsh/agent-presets/hades-qa/agent.cordis.yml` 的 `prefix`）—— 决定唤醒后说不说话

---

## 二、服务清单

四个计划任务，登录时自动启动，每 5 分钟自愈：

| 任务名 | 作用 | 端口 |
|---|---|---|
| `HadesKB` | 知识库 HTTP API（Python） | `0.0.0.0:8137` |
| `NeroNet` | OneBot v11 网关（QQ ↔ 桥接） | `3000`(HTTP) / `3001`(WS) |
| `DshWeb` | DeepSeek Harness Web 服务 | `127.0.0.1:3080` |
| `QqBridge` | QQ ↔ DSH 桥接 | `127.0.0.1:3100`（控制台） |

依赖关系：`QQ客户端` ← `NeroNet` ← `QqBridge` → `DshWeb` → `HadesKB`

---

## 三、关键配置文件

### 1. 桥接配置 `C:\qq-bridge\config.json`

```json
{
  "mode": "reserved2",
  "agentPreset": "hades-qa",
  "socialV2": {
    "agentPreset": "hades-qa",
    "enabled": true,
    "wake": {
      "recommendedAtMention": true,      // ← 只认 @
      "recommendedNameMention": false,   // ← 不认叫名字
      "recommendedQuestion": false,      // ← 不认「问号」
      "recommendedPoke": false,          // ← 不认戳一戳
      "recommendedProbability": 0,       // ← 不随机搭话
      "recommendedKeywords": []          // ← 不认关键词
    },
    "proactive": { "enabled": false },   // ← 不主动搭话
    "sticker": { "enabled": false },     // ← 不发表情
    "media": { "enabled": false }
  }
}
```

> ⚠️ **`mode` 必须是 `reserved2`**。在 `chat` 模式下桥接会直通转发所有消息，
> 上面的 `socialV2` 配置完全不生效 —— 这是之前「对什么都回」的根因。

> ⚠️ `socialV2.agentPreset` 必须显式写。`reserved2` 模式优先读它，
> 缺失时会回退到 `qq-chat-v2`，而那个 preset 不存在，导致建不出会话。

### 2. DSH 配置 `C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml`

**必须挂两个 MCP 服务**，缺一个都不行：

```yaml
# === mcp-onebot BEGIN ===
- insert:
    - id: mcp-onebot
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: onebot
        transport: stdio
        command: 'C:\Program Files\nodejs\node.exe'
        args:
          - 'C:\qq-bridge\src\mcp-onebot-safe.js'
        env:
          ONEBOT_WS_URL: 'ws://127.0.0.1:3001/'
          ONEBOT_HTTP_URL: 'http://127.0.0.1:3000'
          ONEBOT_ACCESS_TOKEN: '你的 OneBot token'
          ONEBOT_MESSAGE_FORMAT: 'array'
          QQ_BRIDGE_DIR: 'C:\qq-bridge'
        toolCallTimeoutMs: 60000
# === mcp-onebot END ===
```

> ⚠️ **这是「@ 了不回复」的根因。** `reserved2` 模式下，模型的输出默认
> **不会自动转发**（日志显示「AI 内部输出（不自动转发）」），必须由模型主动调用
> `qq_send_group_message` / `qq_reply` 才发得出去。没注册 onebot MCP 时，
> 它答得再对也发不出来 —— 只能在日志里看到它写的答案。

```yaml
# === hades-kb MCP BEGIN ===
- insert:
    - id: mcp-hades-kb
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: hades-kb
        transport: stdio
        command: 'C:\Users\HPCT\tools\python\python.exe'
        args:
          - 'D:\hades-kb\tools\hades_kb_mcp.py'
        env:                          # ← 必须有，否则知识库返回 401
          HADES_KB_API: 'http://127.0.0.1:8137'
          HADES_KB_TOKEN: 'vmdev'
          HADES_KB_DIR: 'D:\hades-kb'
          PYTHONIOENCODING: 'utf-8'
        toolCallTimeoutMs: 60000
# === hades-kb MCP END ===
```

> ⚠️ `env.HADES_KB_TOKEN` 必须和知识库启动参数 `--token` 一致。
> 缺这个环境变量时，MCP 每个请求都 401，机器人会说「资料库连不上」。
> 这是之前「一直不查知识库」的根因。

### 3. 人格 `C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml`

`prefix` 里定义了开口规则：先判断有没有 @，再判断是不是 Hades 话题，最后才查资料库。

---

## 四、日常维护

### 看状态

```powershell
# SSH 进虚拟机
ssh -i 你的密钥 HPCT@192.168.122.129

# 四个任务是否在跑
Get-ScheduledTask -TaskName HadesKB,NeroNet,DshWeb,QqBridge | Select TaskName,State

# 端口是否在听
netstat -ano | findstr "8137 3080 3000 3001 3100"

# 知识库健康
curl http://127.0.0.1:8137/health
```

### 看日志

| 日志 | 位置 |
|---|---|
| 桥接 | `C:\qq-bridge\logs\bridge.out` |
| DSH | `C:\qq-bridge\logs\dshweb.out` |
| 知识库 | `D:\hades-kb\_logs\kb.err` |
| 工具限制 | `C:\qq-bridge\state\tool-restrict.log` |

关键日志行：

- `会话 group:xxx 已挂载 preset hades-qa` —— 预设正常
- `模式: reserved2` —— 模式正确
- `[reserved2] 唤醒 group:xxx（atMention）` —— 被 @ 唤醒
- `AI 内部输出（不自动转发）: 这条消息…没人 @ 我…不需要接话` —— 正确沉默

### 重启

```powershell
# 单个
Stop-ScheduledTask -TaskName QqBridge
Start-ScheduledTask -TaskName QqBridge

# 全部（按依赖顺序）
foreach ($t in @("QqBridge","DshWeb","NeroNet","HadesKB")) { Stop-ScheduledTask -TaskName $t }
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) { Start-ScheduledTask -TaskName $t }
```

> DSH 重启后 token 会变。`QqBridge` 重启时会自动重读，但如果只重启 DshWeb，
> 需要手动把新 token 写进 `config.json` 的 `dsh.authToken`：
> ```powershell
> $tl = Get-Content C:\qq-bridge\logs\dshweb.out | Select-String "token="
> ```

### 关掉机器人（保留服务）

```powershell
Stop-ScheduledTask -TaskName QqBridge
```

这样 QQ 和知识库还在跑，但不再处理群消息。

---

## 五、改行为规则

### 想让它也回应「叫名字」

`config.json` → `socialV2.wake.recommendedNameMention` 改成 `true`。

### 想让它回应某些关键词

```json
"recommendedKeywords": ["哈迪斯", "Hades", "祝福", "形态", "解锁"],
"recommendedProbability": 0    // 保持 0，不放随机搭话
```

改完重启 `QqBridge`。

### 想改回答风格 / 规则

编辑 `C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml` 里的 `prefix`，
然后重启 `QqBridge`（DSH 也要重启才能重载预设）。

> YAML 冒号后要空格，缩进用空格不用 Tab，改完先用在线 YAML 校验器过一遍。

---

## 六、知识库

| 项 | 值 |
|---|---|
| 位置 | `D:\hades-kb\` |
| 规模 | 4773 文件 / 834 MB |
| 数据 | hades1 115,879 条 / hades2 558,152 条 |
| 配方库 | 816 条解锁条件（含对话前置链） |
| 检索延迟 | 0.05 ~ 0.17 秒 |

6 个 MCP 工具：

| 工具 | 用途 |
|---|---|
| `hades_recipe` | **解锁条件**（武器形态、图鉴、升级…），自动展开前置链 |
| `hades_search` | 通用检索，返回带出处的原文 |
| `hades_answer` | 直接给回答正文 |
| `hades_entry` | 按条目 Id 取全部语言原文 |
| `hades_code` | 标识符 → 文件:行 + 上下文 |
| `hades_stats` | 库规模 |

验证命令：

```powershell
# 直接测 MCP 工具（不经 QQ）
$env:HADES_KB_API = "http://127.0.0.1:8137"
$env:HADES_KB_TOKEN = "vmdev"
python D:\hades-kb\tools\recipe_lookup.py "关羽形态怎么解锁"
```

---

## 七、排障对照表

| 现象 | 原因 | 修法 |
|---|---|---|
| 对闲聊也回复 | `mode` 不是 `reserved2` | 改 `config.json` 的 `mode` |
| **@ 了不回复，但日志里有答案** | 缺 `mcp-onebot`，模型发不出去 | 补 onebot MCP 配置后重启 DSH |
| 工具报 `Unrecognized key: "group_id"` | 参数名写错，应为 `groupId` | 见下方参数说明 |
| 被 @ 也不回，日志无任何反应 | preset 没挂上 | 看日志「已挂载 preset」 |
| 说「资料库连不上」 | MCP 缺 `HADES_KB_TOKEN` | 补 `env` 段后重启 DSH |
| 报 `preset "qq-chat-v2" 不在清单` | `socialV2.agentPreset` 缺失 | 显式写 `hades-qa` |
| 回复发不出去 `result=120` | 机器人被群管理禁言 | 找群主解除，或换群 |
| 图片消息报错 | 模型不支持图片 | 忽略，或换支持视觉的模型 |
| MCP 工具列表为空 | DSH 未加载 mcp-client | `dsh --profile web --dump-config` 检查 |

### 发送工具的正确参数

`reserved2` 下所有发送工具都要带 `token`（会话令牌，桥接在唤醒提示里下发，不是 OneBot 的 accessToken）。

```jsonc
// qq_send_group_message
{
  "groupId": 958971920,        // 注意是 groupId，不是 group_id
  "message": "回答正文",
  "token": "唤醒提示里的【会话令牌】"
}

// qq_reply（引用回复）
{
  "groupId": 958971920,
  "replyToMessageId": 1182436364,
  "message": "回答正文",
  "token": "..."
}

// qq_send_message（统一发送，推荐）
{
  "token": "...",
  "messages": "一条"        // 或 ["第一条", "第二条"]
}
```

### 怎么判断它到底有没有在干活

看 `C:\qq-bridge\state\qq-activity.log`（比 bridge.out 更直白）：

| 日志 | 含义 |
|---|---|
| `消息已入未读：@你 关羽形态怎么解锁` | 收到 @ 了 |
| `工具统一发送：成功 1/1 条` | **发出去了（成功）** |
| `AI 内部输出：...` | 模型答了但没发 → 缺 onebot MCP |
| `已安排回复检查唤醒` | 正常收尾 |

看 `C:\qq-bridge\logs\bridge.out`：

| 日志 | 含义 |
|---|---|
| `[reserved2] 唤醒 group:xxx（atMention）` | **被 @ 唤醒了**（说明触发正常） |
| `工具已发送消息，跳过自动转发` | 模型成功调用了发送工具 |
| `AI 内部输出（不自动转发）: ...` | **模型答了但没发** → 缺 onebot MCP |
| `已投递 group:xxx: ...` | 消息成功发出去了 |
| `QQ 发送失败 ... result=120` | 被禁言了 |
| `AI 内部输出: ...没人 @ 我...不需要接话` | 正确地选择沉默 |

---

## 八、已知遗留

1. **模型不支持图片**：`deepseek-v4-flash` 无视觉能力，群里发图会让这一轮报错。
   要处理图片需换 `qwen3-vl-flash` 等带视觉的模型，但那需要同时改 `socialV2` 的媒体配置。

2. **ffmpeg 未安装**：动图/视频抽帧会失败（只取首帧）。装 ffmpeg 后可解决。

3. **禁言风险**：机器人被群管理禁言时（`result=120`），能接收消息但发不出去。
   这不是程序问题，需要群内处理。
