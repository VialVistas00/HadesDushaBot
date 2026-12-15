# Hades 资料问答机器人 · 接入说明

把 `/opt/hades-kb` 的资料库接到 QQ 群里，让机器人 @ 到就查源码作答。

## 现状（已上线）

| 项 | 值 |
|---|---|
| 目标群 | `958971920` |
| 机器人 | 杜莎（QQ `3040423776`） |
| 预设 | `hades-qa`（DSH preset，已注册） |
| 模式 | `reserved2`（二代仿真：文本不自动转发，靠工具发送） |
| 资料库 | `http://127.0.0.1:8137`（hades-kb.service） |
| MCP | `mcp__hades-kb__*`，由 DSH 以 stdio 拉起 `tools/hades_kb_mcp.py` |

## 一次问答的完整路径

```
群友 @杜莎 提问
   ↓ OneBot ws://127.0.0.1:3001
NeroNet（QQ 适配层，:3000/:3001/:5100）
   ↓
qq-bridge（:3100 控制台，state/sessions.json 记录会话）
   ↓ DSH HTTP :3080，preset = hades-qa
DSH 会话（模型 deepseek-v4.1-flash-1017）
   ↓ persona 要求先查再答
mcp__hades-kb__hades_search  ← stdio MCP
   ↓ HTTP GET /search
hades-kb.service :8137  ← SQLite FTS5（67 万条文本 + 4.2 万代码符号）
   ↓ 返回官方原文 + 条目Id + 文件:行
模型组织答案 → mcp__onebot__qq_send_message → 群里
```

## 关键文件

| 路径 | 作用 |
|---|---|
| `/opt/hades-kb/` | 资料库（raw + index + HTTP 服务 + MCP） |
| `/opt/hades-kb/tools/hades_kb_mcp.py` | **MCP 服务器**（stdio，DSH 装载） |
| `/opt/hades-kb/hades_kb_server.py` | **HTTP 服务**（:8137，systemd `hades-kb`） |
| `/root/qq-bridge/dsh/agent-presets/hades-qa/` | **预设源文件**（persona 正文在这里改） |
| `/root/qq-bridge/plugins/qq-agent-presets/presets/hades-qa.patch.yml` | 编译后的 patch 行 |
| `/root/.dsh/profiles/web/cordis.patch.yml` | DSH 实际加载的配置（含 mcp-hades-kb + preset-hades-qa） |
| `/root/qq-bridge/plugins/qq-agent-presets/qq-tool-restrict.mjs` | 白名单（已放行 `mcp__hades-kb__`） |
| `/root/qq-bridge/config.json` | 桥接配置（`socialV2.agentPreset = hades-qa`） |

## 改 persona

改 `/root/qq-bridge/dsh/agent-presets/hades-qa/agent.cordis.yml`，然后：

```bash
bash /tmp/rebuild_preset.sh        # 重新编译 + 并入 profile
systemctl restart dsh-web           # 必须在清会话之后生效
python3 -c "import json;json.dump({'sessions':{},'sessionPolicies':{}},open('/root/qq-bridge/state/sessions.json','w'))"
systemctl restart qq-bridge
```

> ⚠️ 三条踩过的坑，改配置时务必注意：
> 1. `reserved2` 模式下预设取 **`socialV2.agentPreset`**，不是 `agentPreset`。
> 2. `cordis:group` 行必须带 `group: true` 与 `isolate:`，否则报
>    `Preset services require isolate realms: compaction, toolResultPruner`。
> 3. `qq-tool-restrict` 的 `name` 必须是裸说明符 `qq-agent-presets/qq-tool-restrict.mjs`，
>    写成 `./qq-tool-restrict.mjs` 会报 `never started`（按 profile 目录解析，找不到文件）。

## 节奏配置（防刷屏/防复读）

`config.json` → `socialV2`：

```json
{
  "agentPreset": "hades-qa",
  "autoReplyCheckMs": 120000,
  "wake": {
    "recommendedAtMention": true,
    "recommendedQuestion": true,
    "recommendedNameMention": false,
    "recommendedPoke": false,
    "recommendedProbability": 0,
    "recommendedKeywords": [],
    "maxWakePerMinute": 1,
    "maxWakePerHour": 20
  },
  "send": {
    "burstEnabled": false,
    "maxSendPerMinute": 2,
    "maxSendPerHour": 30,
    "maxMessageChars": 400
  },
  "proactive": { "enabled": false, "probability": 0 }
}
```

persona 里另有一节「不许复读、不许自循环（硬性）」，约束单轮最多 1 条、不回应自己的输出、被骂不辩解。

## 验收记录

| 检查项 | 结果 |
|---|---|
| 4 个服务 | dsh-web / qq-bridge / neronet / hades-kb 全部 active + enabled |
| 会话预设 | `["reserved2","hades-qa",null]` |
| DSH preset 清单 | 含 `hades-qa` |
| 知识库被真实调用 | HTTP 日志可见 `/search`、`/entry`、`/code` 连续调用 |
| 实测问答 1 | 「阿卡那牌怎么升级」→ 答出灰烬祭坛 + 尘灰，带出处 `MetaRank1_Icon / Melinoe_1664`，并明说「升一阶花多少没写」 |
| 实测问答 2 | 「矛的第四形态如何解锁」→ 答出关羽形态 + 吸血机制，带出处 `GuanYuSpin / SpearSpinTravel`，明说解锁步骤查不到、不瞎编 |
| 空结果降级 | 不相关提问返回 hit=false，模型如实说查不到 |

## 运维命令

```bash
# 状态
systemctl status hades-kb dsh-web qq-bridge
curl -s http://127.0.0.1:8137/health

# 只看问答链路日志
journalctl -u hades-kb -f        # 资料库访问记录（能看到模型查了什么）
journalctl -u qq-bridge -f       # 桥接（会话、发送、唤醒）

# 直接测试资料库
TOKEN=$(cat /etc/hades-kb/token)
curl -s -G -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8137/answer \
  --data-urlencode "q=宙斯 闪电 祝福" --data-urlencode "game=hades1"
```

## 回滚

```bash
# 回到原来的聊天预设
python3 -c "
import json
p='/root/qq-bridge/config.json'
d=json.load(open(p,encoding='utf-8'))
d['socialV2']['agentPreset']='qq-chat-v2'
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
"
systemctl restart qq-bridge

# 撤销工具白名单
cp /root/qq-bridge/plugins/qq-agent-presets/qq-tool-restrict.mjs.bak-* \
   /root/qq-bridge/plugins/qq-agent-presets/qq-tool-restrict.mjs
systemctl restart dsh-web
```
