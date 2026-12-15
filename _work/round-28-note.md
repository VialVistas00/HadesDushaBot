
---

## 十七、2026-11-27 04:00 巡检轮次（**找到 preset 真正的加载链路**）

### 缺口来源

```
| 回答推脱 | 1 |
```
```
[03:59:42 / 04:00:28] 喂狗食物的出现规律资料库里真没有…
```

### 一、上一轮遗留的问题解决了：preset 有三段链路

上一轮我改了「源文件」却不知道 DSH 读的是另一份，本轮把整条链路挖清了：

```
① 源（人改这里）
   C:\qq-bridge\dsh\agent-presets\hades-qa\{preset.yml, agent.cordis.yml}
        ↓  node scripts/build-agent-preset-patches.mjs
② 产物
   C:\qq-bridge\plugins\qq-agent-presets\presets\hades-qa.patch.yml
        ↓  手动复制（两个 qq-agent-presets 都是普通目录，不是 junction）
③ DSH 实际读取
   C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\presets\hades-qa.patch.yml
```

**两个致命点，卡住了前面两轮的所有努力**：

| 坑 | 实情 |
|---|---|
| 生成器不认它 | `build-agent-preset-patches.mjs` 第 27 行 `PRESETS = ['qq-chat', 'qq-chat-v2']` —— **hades-qa 不在列表里**，跑脚本也不会生成它的 patch |
| 目录不是链接 | 两个 `qq-agent-presets` 都是 `Attributes=Directory`、`LinkType=` 为空 —— **普通目录，不是 junction**，产物不会自动流到 DSH |

结果：`hades-qa.patch.yml` 停在 **11-25 13:28**（9540 字节），比我们所有修改都早。
这就是为什么 01:00 改工具描述、02:00 改 preset，bot 两次都没变 —— **它读的是一份 11-25 的旧 prompt**。

### 二、修了什么

| # | 改动 | 验证 |
|---|---|---|
| 1 | `PRESETS` 加上 `'hades-qa'` | 跑生成器输出：`· 已是最新 qq-chat` / `· 已是最新 qq-chat-v2` / `✓ 已生成 hades-qa` —— **另外两个没被动** |
| 2 | 生成新 patch | 9540 → **26255 字节**，含「数值、倍率、形态编号」「按顺序试完这三步」「问形态编号」「数值不归 search」；旧文案「怎么解锁…先用这个」已消失 |
| 3 | 同步到 DSH 读取位置 | 复制后 sha 一致（a800c55bc066），旧版备份为 `.bak-presetsync-040117` |
| 4 | 重启 DSH | 四任务 Running |

> 注：上一轮我把「首选工具」记成 preset 里的词，其实那是 **MCP 工具描述**（`hades_kb_mcp.py`）里的。
> preset 里正确的新词是「数值、倍率、形态编号」等 —— 本轮已确认它们在产物里。

### 三、本轮还补了一条库条目

`h1_cerberus_treat` —— 冥府狗粮：

- **能确认**：`CerberusTreat`，`ConditionalItemData.lua:4013`，`ActivateNames = { "HouseCerberusTreats01" }`
- **确认没有**：出现规律。`LootData.lua` / `RoomData.lua` / `EncounterData.lua` / `Interactables.lua` 全无喂狗相关；
  全 hades1 Scripts 里 `Cerberus` + `Treat/Food/Snack/Feed` 只在上面那一处命中；
  中文文本「狗粮/喂狗/投喂」**零命中**（是玩家口语）

所以 bot 说「查不到规律」是对的，条目里把「扫过哪些文件」写清楚了。

### 四、踩到的两个技术坑

| 坑 | 现象 | 修法 |
|---|---|---|
| `_work/struct.py` 劫持标准库 | `import hades_kb_mcp` 报 `ValueError: I/O operation on closed file`，堆栈指向我自己的 struct.py | 重命名为 `.bak-stdlib-conflict-*`；顺带扫了 `_work` 下所有与标准库同名的 .py，只有这一个 |
| python 字符串格式化吞 tuple | `"%s" % (s if s else "不存在")` 当 s 是 tuple 时报 `not all arguments converted` | 先 `str()` 再喂 |

### 五、验证

```
A) 生成器：hades-qa ✓ 已生成，qq-chat / qq-chat-v2 · 已是最新（未被动）      ✅
B) 产物 YAML 合法（node js-yaml）：YAML_OK rows=1                            ✅
C) 产物含 5 条新规则、旧文案 2 条均已消失                                     ✅
D) 产物与 DSH 读取位置 sha 一致（a800c55bc066）                              ✅
E) h1_cerberus_treat × 4 种问法 + 回归 6 项                                  ✅
F) 重跑扫描：0 新增 / 已处理跳过 22                                          ✅
G) 四任务 Running，token 刷新                                                ✅
```

### 六、教训

> **「改了源文件」和「改了系统读的东西」之间，可能隔着一次构建 + 一次搬运。**
>
> 这三轮的轨迹：
> - 01:00 改工具 description（对，但被 preset 覆盖）
> - 02:00 改 preset 源文件（对，但没生成、没同步）
> - 03:00 发现同步目标不存在，但没找到 DSH 到底读哪
> - **04:00 才找到：源 → 构建产物 → 另一个目录**
>
> 每次我都验证了「改的地方对不对」，却**没验证过「系统读的是不是这一份」**。
> 判断方法其实很简单：**改完之后 grep 一下 DSH 真正加载的文件，看新词在不在**。
> 这个动作应该在第一轮就做。

> **生成器自己的输入清单也要检查。**
> `PRESETS = ['qq-chat','qq-chat-v2']` —— 一行数组，quietly 把 hades-qa 排除在外。
> 跑 `node build.js` 看到「Done」就以为全生成了，其实它只生成了它认识的那两个。

> **两个同名目录，先确认是链接还是副本。**
> `os.path.islink` / PowerShell 的 `LinkType` 一眼就能看。
> 我前面假设了「node_modules 里的应该是 junction」，实际是两份实体目录，各自演进。

> **工具目录不要放与标准库同名的文件。**
> `struct.py` 让 `import struct` 拿到我的脚本，报了一个完全无关的错。
> 临时脚本要么放独立目录，要么统一加前缀（如 `probe_*.py`）。
