# Hades 知识库 HTTP API

给 QQ 机器人（NeroNet / OneBot v11）在服务器本地回环上查询 Hades / Hades II 源码与文本的接口。

- **监听**：`127.0.0.1:8137`（只回环，不对外网暴露）
- **鉴权**：除 `/health` 外均需 `Authorization: Bearer <TOKEN>`
- **令牌**：`/etc/hades-kb/token`（权限 600，仅 root 可读）
- **数据**：`/opt/hades-kb/`

---

## 部署形态

| 项 | 值 |
|---|---|
| systemd 单元 | `/etc/systemd/system/hades-kb.service` |
| 开机自启 | 已启用（`enabled`） |
| 崩溃重启 | `Restart=always`，间隔 3s |
| 加固 | `NoNewPrivileges` / `PrivateTmp` / `ProtectSystem=strict` / `ProtectHome=read-only` |
| 内存占用 | 约 50 MB |
| 单请求延迟 | 中位 43 ms（并发 8 线程 28 req/s） |

常用运维：

```bash
systemctl status hades-kb
systemctl restart hades-kb
journalctl -u hades-kb -f
cat /etc/hades-kb/token
```

---

## 接口一览

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/health` | 健康检查（无需鉴权） |
| GET | `/stats` | 库规模（条目数 / 符号数 / 语言） |
| GET | `/search` | 检索并返回结构化证据（给需要自己组织语言的场景） |
| GET | `/answer` | **直接返回可发的回答正文**（大多数情况用这个） |
| GET | `/entry` | 按 Id 取全部语言原文 |
| GET | `/code` | 标识符 → 文件:行 + 上下文 |
| GET | `/file` | 读知识库原文文件 |
| POST | `/batch` | 一次问多个问题 |

通用参数：`game` = `hades1` / `hades2` / 省略（两作都查）；`limit` = 返回条数（默认 6，上限 20）。

---

## 调用示例

### 主用：`/answer`

```bash
curl -s -H "Authorization: Bearer $TOKEN" -G http://127.0.0.1:8137/answer \
  --data-urlencode "q=银颅 特殊怎么用" \
  --data-urlencode "game=hades2" \
  --data-urlencode "limit=3"
```

```json
{
  "ok": true,
  "query": "银颅 特殊怎么用",
  "hit": true,
  "reply": "【Hades 资料库】银颅 特殊怎么用\n\n依据（游戏内官方文本）：\n1. 【hades2】Game/Text/en/HelpText.en.sjson\n   Id: HiddenAspectRevealed_Lob  (en)\n   DisplayName: The Argent Skull\n...",
  "citations": [
    "hades2 :: Game/Text/en/HelpText.en.sjson :: HiddenAspectRevealed_Lob",
    "hades2 :: Scripts/PowersLogic.lua:4687"
  ]
}
```

`hit: false` 表示知识库没有相关内容，此时 `reply` 是一句「没检索到」的提示，**不要拿它当答案发出去**——应当由机器人换个说法或直接说不知道。

### `/search`（需要自己拼话时才用）

```bash
curl -s -H "Authorization: Bearer $TOKEN" -G http://127.0.0.1:8137/search \
  --data-urlencode "q=宙斯 闪电 祝福" --data-urlencode "game=hades1" --data-urlencode "limit=3"
```

```json
{
  "ok": true,
  "hit": true,
  "matched_glossary": ["祝福", "宙斯", "闪电"],
  "expanded_terms": ["lightning", "zeus"],
  "text": [
    {"cite": "[hades1] Game/Text/en/HelpText.en.sjson :: ZeusBonusBounceTrait_Initial (en)",
     "game": "hades1", "id": "ZeusBonusBounceTrait_Initial", "lang": "en",
     "text": "DisplayName: Storm Lightning | Description: Your chain-lightning effects bounce more times before expiring..."}
  ],
  "code": [
    {"cite": "[hades1] Scripts/LootData.lua:51 :: table ZeusLightningDebuff",
     "file": "Scripts/LootData.lua", "line": 51}
  ]
}
```

### 其余

```bash
# 按 Id 取全语言原文
curl -s -H "Authorization: Bearer $TOKEN" -G http://127.0.0.1:8137/entry \
  --data-urlencode "id=ZeusWeaponTrait" --data-urlencode "game=hades1"

# 查代码
curl -s -H "Authorization: Bearer $TOKEN" -G http://127.0.0.1:8137/code \
  --data-urlencode "ident=CheckOmegaBlitzTrigger" --data-urlencode "game=hades2" --data-urlencode "lines=20"

# 读文件
curl -s -H "Authorization: Bearer $TOKEN" -G http://127.0.0.1:8137/file \
  --data-urlencode "path=Scripts/TraitData.lua" --data-urlencode "game=hades2" --data-urlencode "lines=50"

# 批量
curl -s -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -X POST http://127.0.0.1:8137/batch \
  -d '{"queries":["宙斯 闪电","墨利诺厄 银颅"],"limit":2}'
```

---

## 接到 NeroNet / OneBot

NeroNet 的 OneBot HTTP 在 `127.0.0.1:3000`，机器人在同一台机器上，直接 `127.0.0.1:8137` 即可，无需过网。

典型流程（伪代码）：

```js
// 1. 收到 @ 消息
if (msg.atMe) {
  const q = stripAt(msg.text);

  // 2. 问知识库
  const r = await fetch(`http://127.0.0.1:8137/answer?${new URLSearchParams({
    q, limit: '3', game: guessGame(q)   // 用户提"墨利诺厄/赫卡忒"→hades2，"扎格/冥河"→hades1
  })}`, { headers: { Authorization: `Bearer ${TOKEN}` } }).then(r => r.json());

  // 3. 有命中就发正文；没命中就别硬答
  if (r.hit) sendGroupMsg(groupId, r.reply);
  else sendGroupMsg(groupId, '这个我没查到，说具体点？');
}
```

注意事项：

1. **别把 `reply` 原样丢进群**——里面带 `Id:` 和文件路径，给群里看可以保留（用户要的就是"最权威、可核对"），但如果觉得太长，可以用 `/search` 自己拼短版。
2. **`hit=false` 必须当真**：库里有 67 万条文本，但只覆盖游戏本身，问游戏外的东西就是查不到。
3. **`game` 参数能显著提升准确度**：两作同名条目很多（比如都有 Zeus 祝福），不指定时两作混排。

---

## 文件

```
/opt/hades-kb/
├─ hades_kb_server.py     HTTP 服务主体（本文件说明的对象）
├─ kb.py                  检索器
├─ hades_answer.py        回答组装
├─ tools/kb_mcp_server.py MCP 版本（若走 DSH 则用这个，不用 HTTP）
├─ raw/                   两作收录的源码与文本（4758 文件 / 320 MB）
├─ index/                 kb.sqlite 检索库（515 MB）+ 清单
└─ README.md              知识库本身的说明（收录边界等）
```

## 更新知识库

游戏更新后：

1. 本机 `python hades-kb\tools\rebuild.py --full`
2. 重新打包上传、解包到 `/opt/hades-kb/`
3. `systemctl restart hades-kb`
