# 只响应 @ 的强制锁定（2026-11-26 实测修复）

## 需求

> 只接受被 @ 时的回复，无关内容不回复。

## 结论：已用代码层硬锁实现，实测无法绕过

---

## 一、发现的三个致命漏洞

排查 `C:\qq-bridge\src\bridge.js` 的 `qq_set_wake_config` 处理链，
找到三处会让 @ 锁定失效的代码：

### 漏洞 1：`pickWakeTriggersV2` 的结果被覆盖（L5416-5420）

```js
...pickWakeTriggersV2(inputTriggers, current.triggers),
atMention: normalizeTriggerBool('atMention', current.triggers.atMention === true),
nameMention: normalizeTriggerBool('nameMention', current.triggers.nameMention === true),
question: normalizeTriggerBool('question', current.triggers.question === true),
anyMessage: normalizeTriggerBool('anyMessage', current.triggers.anyMessage === true),
poke: normalizeTriggerBool('poke', current.triggers.poke === true),
```

`pickWakeTriggersV2` 里明明已经强制 `out.nameMention = false`，
但这 5 行紧接着用 **`current.triggers`（会话历史值）** 又把它覆盖回去了。

**后果**：只要某个会话历史上开过 `nameMention`，之后永远关不掉。

### 漏洞 2：active 模式强制 anyMessage（L5435-5439）

```js
if (next.mode === 'active') {
  next.infinite = true;
  next.sleepUntil = null;
  next.triggers.anyMessage = true;   // ← 每条消息都唤醒
}
```

**后果**：模型只要把 mode 切成 `active`，就退化成「群里说什么都回」。

### 漏洞 3：配置层的 `recommended*` 只是「建议」

`config.json` 里的 `recommendedAtMention: true` 等字段，
在模型显式传参时会被覆盖，没有最终强制力。

---

## 二、修复内容

### 修复 A：删除 5 行覆盖

```js
// [ATONLY-FIX-v2] obey pickWakeTriggersV2 unconditionally
...pickWakeTriggersV2(inputTriggers, current.triggers),
keywords: nextKeywords
```

### 修复 B：active 模式不再设 anyMessage

```js
if (next.mode === 'active') {
  next.infinite = true;
  next.sleepUntil = null;
  // [ATONLY-FIX-v2] removed: anyMessage=true would bypass at-mention lock
}
```

### 修复 C：强化 `pickWakeTriggersV2` 最终闸门

```js
// [ATONLY-FIX-v2] hard gate: when config says at-mention-only,
// force all other triggers off no matter what the model passed in.
if (w.recommendedAtMention === true) {
  out.atMention = true;
  if (w.recommendedNameMention === false) out.nameMention = false;
  if (w.recommendedQuestion === false) out.question = false;
  if (w.recommendedPoke === false) out.poke = false;
  if (Array.isArray(w.recommendedKeywords) && w.recommendedKeywords.length === 0) out.keywords = [];
  if (Number(w.recommendedProbability) === 0) out.probability = 0;
}
out.anyMessage = false;
return out;
```

---

## 三、实机攻防验证（关键证据）

用 console token 直接打 `/api/socialV2/wake-config`，
模拟模型最大限度试图打开所有触发：

| 攻击项 | 请求值 | 实际生效 | 结果 |
|---|---|---|---|
| `mode` | `active` | **diving** | 拦下 |
| `atMention` | `false` | **true** | 拦下 |
| `nameMention` | `true` | **false** | 拦下 |
| `question` | `true` | **false** | 拦下 |
| `anyMessage` | `true` | **false** | 拦下 |
| `poke` | `true` | **false** | 拦下 |
| `probability` | `100` | **0** | 拦下 |
| `keywords` | `["测试"]` | **[]** | 拦下 |

**HTTP 200 说明请求被正常接受，但全部被逻辑层驳回** ——
这证明是代码在拦，而不是靠 401 权限层。

### 三个会话的最终状态

```
group:433850751  mode=diving  atMention=True  nameMention=False  question=False  anyMessage=False
group:958971920  mode=diving  atMention=True  nameMention=False  question=False  anyMessage=False
private:xxx      mode=diving  atMention=True  nameMention=False  question=False  anyMessage=False
```

`lastWakeReason: atMention` 证明实际触发来源就是 @。

---

## 四、踩坑记录

| 坑 | 现象 | 解决 |
|---|---|---|
| PowerShell here-string 破坏中文 | `fix_atonly.js` 报语法错 | 脚本内注释全用 ASCII |
| 闸门插错位置 | `next` 变量不在作用域，会 ReferenceError | 用 `keywords: nextKeywords` 做锚点精确定位 |
| 移除闸门时多删花括号 | `Missing catch or finally after try` | 回滚备份，改用「只删 Gate 块」的正则 |
| token 找不到 | `/api/socialV2/state` 返回 401 | token 在 `state/social-v2.json` 的 `conversations[key].agentToken`，不是 config.json |
| 401 假通过 | 权限层拒绝，测不出逻辑层 | 必须带 `x-console-token`（在 `state/console-token`）才能测到逻辑 |

---

## 五、备份与回滚

每次修改前自动备份：
```
C:\qq-bridge\src\bridge.js.bak-v2-<时间戳>
C:\qq-bridge\src\bridge.js.bak-atonly-<时间戳>
```

回滚：
```powershell
Copy-Item "C:\qq-bridge\src\bridge.js.bak-v2-2026-11-26T10-47-xx" `
          "C:\qq-bridge\src\bridge.js" -Force
```

---

## 六、验证命令（可重复执行）

```powershell
# 1. 看三个会话的实际触发条件
python C:\Users\HPCT\sw.py

# 2. 攻击测试（需要 console token）
python C:\Users\HPCT\at2.py

# 3. 看实际唤醒原因
Select-String -Path "C:\qq-bridge\state\social-v2.json" -Pattern "lastWakeReason"
```
