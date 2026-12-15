# 部署在本机（Windows 笔记本）

阿里云那台机器（1.6G 内存）因 OOM 反复失联，机器人后端已改到本机运行。
本机只提供**知识库服务**，QQ 端仍跑在其他机器上，通过局域网调用。

---

## 当前状态

| 项 | 值 |
|---|---|
| 服务 | `hades-kb` HTTP API |
| 监听 | `0.0.0.0:8137` |
| 本机访问 | `http://127.0.0.1:8137` |
| 局域网访问 | `http://10.60.238.235:8137` |
| 鉴权 | `Authorization: Bearer localdev` |
| 开机自启 | 计划任务 `HadesKB`（登录时触发） |
| 数据 | `D:\数据文件\项目\Hades杜莎bot\hades-kb\` |

实测延迟：回环 0.05s，局域网 0.06–0.16s。

---

## 服务管理

```powershell
# 启动（幂等，已在跑则跳过）
powershell -ExecutionPolicy Bypass -File D:\数据文件\项目\Hades杜莎bot\hades-kb\start-hades-kb.ps1

# 只允许本机访问
powershell -ExecutionPolicy Bypass -File ...\start-hades-kb.ps1 -LocalOnly

# 停止
Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
  Where-Object { $_.CommandLine -like '*hades_kb_server*' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }

# 计划任务
Start-ScheduledTask   -TaskName HadesKB
Get-ScheduledTaskInfo -TaskName HadesKB

# 日志
Get-Content D:\数据文件\项目\Hades杜莎bot\_work\kb.err -Tail 20
```

---

## 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/health` | 健康检查（免鉴权） |
| GET | `/stats` | 库规模 |
| GET | `/search?q=&game=&limit=` | 检索，返回结构化证据 |
| GET | `/answer?q=&game=&limit=` | 直接返回回答正文 |
| GET | `/entry?id=&game=` | 按 Id 取全语言原文 |
| GET | `/code?ident=&lines=&game=` | 标识符 → 文件:行 + 上下文 |
| GET | `/file?path=&start=&lines=` | 读原文（拒绝 `..` 路径） |
| POST | `/batch` | 批量问答 |

`game` 取值：`hades1` / `hades2` / 省略（两作都查）。

---

## 远程机器如何调用

### 1. 先确认能连通

```bash
curl -s --max-time 5 http://10.60.238.235:8137/health
# 期望：{"ok": true, "service": "hades-kb", ...}
```

连不上时按顺序排查：

| 检查 | 命令 |
|---|---|
| 本机服务在跑 | `Get-NetTCPConnection -LocalPort 8137 -State Listen` |
| 本机防火墙 | 需管理员执行 `New-NetFirewallRule -DisplayName HadesKB-API-8137 -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8137 -Profile Private,Domain` |
| 两台机同网段 | 本机 `10.60.238.235/16`，对方需在 `10.60.0.0/16` 内 |
| 跨网段 | 走 Tailscale，用 Tailscale IP 代替 `10.60.238.235` |

> ⚠️ 防火墙规则当前**未添加**（需要管理员权限）。如果对方连不上，用管理员 PowerShell 跑上面那条 `New-NetFirewallRule`。

### 2. 从远程机器调用

```bash
TOKEN=localdev
curl -s -G -H "Authorization: Bearer $TOKEN" \
  http://10.60.238.235:8137/answer \
  --data-urlencode "q=关羽形态怎么解锁" --data-urlencode "limit=3"
```

返回：

```json
{
  "ok": true,
  "query": "关羽形态怎么解锁",
  "hit": true,
  "reply": "【关羽形态】...【解锁条件】...",
  "citations": ["hades1 :: Scripts/WeaponUpgradeData.lua: 第 86-101 行", ...]
}
```

### 3. 在远程 DSH 里注册为 MCP 工具

把 `hades_kb_mcp.py` 复制到那台机器，然后用环境变量指向本机：

```json
{
  "mcpServers": {
    "hades-kb": {
      "command": "python",
      "args": ["<路径>/hades_kb_mcp.py"],
      "env": {
        "HADES_KB_API": "http://10.60.238.235:8137",
        "HADES_KB_TOKEN": "localdev"
      }
    }
  }
}
```

暴露 6 个工具：`hades_search` / `hades_answer` / `hades_entry` / `hades_code` / `hades_stats` / **`hades_recipe`**。

> `hades_recipe` 是本机的**本地文件**读取（`index/recipe_lib.json`），不走 HTTP。
> 远程机器要用它，必须把 `recipe_lib.json`（658KB）+ `recipe_lookup.py` 一起复制过去，
> 并设置 `HADES_KB_DIR` 指向解压目录。

---

## 安全说明

- 服务监听 `0.0.0.0`，但所有接口（除 `/health`）都要 Bearer token。
- 当前 token 是 `localdev`，仅适合内网。要换：改 `start-hades-kb.ps1` 里的 `$TOKEN` 后重启。
- `/file` 拒绝含 `..` 的路径，实测 `../../../etc/passwd` 返回「非法 path」。
- 防火墙规则限定 `Private,Domain` 配置文件，不会在公共网络暴露。

---

## 数据来源

| 内容 | 位置 |
|---|---|
| 两作源码与文本（4775 文件 / 1078 MB） | `hades-kb\raw\` |
| 全文检索库（515 MB SQLite FTS5） | `hades-kb\index\kb.sqlite` |
| 解锁条件关系图（3078 KB） | `hades-kb\index\unlock_graph.json` |
| 配方库（816 条，658 KB） | `hades-kb\index\recipe_lib.json` |

游戏更新后重建：

```powershell
cd D:\数据文件\项目\Hades杜莎bot\hades-kb
python tools\build_kb.py        # 采集源码（需改 SRC 路径）
python tools\build_index.py     # 结构化
python tools\build_sqlite.py    # 全文检索库
python tools\build_unlock_graph.py   # 解锁关系图
python tools\gen_recipes.py     # 配方库
```

---

## 与旧部署的差异

| | 阿里云（已弃用） | 本机（当前） |
|---|---|---|
| 内存 | 1.6 GB（OOM 反复失联） | 15.7 GB |
| 服务管理 | systemd | 计划任务 `HadesKB` |
| 监听 | 127.0.0.1:8137 | 0.0.0.0:8137 |
| QQ 接入 | NeoNet 同机 | 外部机器调用 HTTP |
| 重启后 | 需手动救 | 自动恢复 |
