# Hades 资料库（kb）

给机器人用的《Hades》《Hades II》源码 / 数据 / 文本知识库。
**只收逻辑层内容**：Lua 脚本、SJSON 数据表、全部语言的 UI 文案与对话字幕、地图文本、Mod 元数据。
**不含任何美术与音频**：Bink 视频、纹理包 `.pkg`、字体位图 `.xnb`、骨架 `.sdb/.gpk`、音源 `.bank/.fsb`、着色器、`.thing_bin` 场景二进制、`.sga` 帧数据，全部在采集阶段按白名单排除。

---

## 1. 规模

| | Hades I | Hades II |
|---|---|---|
| 文本条目（全语言） | 115,879 | 558,152 |
| Lua 符号（表 / 函数） | 12,484 | 29,382 |
| 收录文件 | 884 | 3,854 |
| 原始字节 | 98 MB | 210 MB |

- 文本语言：`zh-CN` `zh-TW` `en` `de` `es` `fr` `it` `ja` `ko` `pl` `pt-BR` `ru` `tr` `uk` `el`
- 排除的美术/音频文件：Hades I 3,747 个（10.8 GB）、Hades II 1,950 个（10.8 GB）
- 术语表：2,330 条中→英映射（218 条人工核心词 + 2,112 条双语文本自动对齐）

---

## 2. 目录

```
hades-kb/
├─ raw/                     收录的原始文件（直接可读，与游戏文件同结构）
│  ├─ hades1/  Scripts/  Game/Text/<lang>/  Subtitles/<lang>/  Game/Obstacles|Projectiles|Units|Weapons/  Maps/  Mods/
│  └─ hades2/  Scripts/  Game/Text/<lang>/  Game/Obstacles|.../  Maps/
├─ index/
│  ├─ kb.sqlite             FTS5 检索库（文本条目 + Lua 符号 + 文件表）
│  ├─ entries.jsonl         全量文本条目（674,031 行）
│  ├─ symbols.jsonl         全量 Lua 符号（41,866 行）
│  ├─ files.tsv             文件级目录（游戏 / 路径 / 字节 / 行数）
│  ├─ inventory.json        收录清单（含 sha1）
│  ├─ excluded.json         被排除的美术/音频文件清单（审计用）
│  ├─ stats.json            分类统计
│  └─ term_map.json         中→英术语表
├─ tools/
│  ├─ rebuild.py            一键重建（5 步）
│  ├─ build_kb.py           采集：白名单复制 + 分类 + 校验
│  ├─ build_index.py        SJSON → 条目，Lua → 符号
│  ├─ build_sqlite.py       建 FTS5（拉丁词元 + 中文 2-gram）
│  ├─ build_terms.py        双语文本自动对齐术语
│  ├─ merge_terms.py        合并核心词表
│  └─ kb_mcp_server.py      MCP 服务器（stdio）
├─ kb.py                    检索器（命令行 + Python API）
└─ hades_answer.py          机器人接入层（生成带引用的回答）
```

---

## 3. 接入机器人

### 3.1 MCP（推荐，DSH / 任何支持 MCP 的 agent 直接可用）

```json
{
  "mcpServers": {
    "hades-kb": {
      "command": "python",
      "args": ["D:\\数据文件\\项目\\Hades杜莎bot\\hades-kb\\tools\\kb_mcp_server.py"]
    }
  }
}
```

暴露 5 个工具：

| 工具 | 作用 |
|---|---|
| `hades_search` | 中/英文提问 → 游戏内文本证据 + 代码位置；自动把中文说法映射成游戏术语 |
| `hades_entry` | 按 Id 精确取回全部语言文案（如 `ZeusWeaponTrait`） |
| `hades_code` | 标识符 → `文件:行号` + 上下文（Lua 表/函数） |
| `hades_file` | 读原文文件，如 `Scripts/TraitData.lua` |
| `hades_stats` | 库规模 |

### 3.2 命令行（QQ 桥接的子进程调用）

```powershell
# 直接出回答正文
python hades-kb\hades_answer.py "宙斯闪电祝福怎么触发" --game hades1

# JSON（含 citations 数组，便于桥接拼引用）
python hades-kb\hades_answer.py "银颅特殊怎么用" --game hades2 --json
```

### 3.3 Python

```python
import sys; sys.path.insert(0, r"D:\数据文件\项目\Hades杜莎bot\hades-kb")
from hades_answer import answer

ans = answer("宙斯闪电祝福怎么触发", game="hades1")
print(ans["reply"])       # 给人看的回答
print(ans["citations"])   # ["hades1 :: Game/Text/en/HelpText.en.sjson :: ZeusWeaponTrait", ...]
```

---

## 4. 检索器命令

```powershell
python hades-kb\kb.py stats
python hades-kb\kb.py search "宙斯 闪电 祝福" --game hades1 --limit 5
python hades-kb\kb.py entry  "ZeusWeaponTrait"
python hades-kb\kb.py sym    "ZeusUpgrade"
python hades-kb\kb.py ctx    "ZeusUpgrade" --lines 30
python hades-kb\kb.py grep   "LightningStrike" --game hades1 --limit 20
python hades-kb\kb.py file   "Scripts/TraitData.lua" --start 1 --lines 60
```

---

## 5. 检索是怎么工作的

1. **预分词**：SQLite FTS5 默认把整段中文当一个 token，中文查不到。建库时额外生成 `tokens` 列 —— 拉丁词按词切，中文按 2-gram + 单字，日文假名/韩文按段切。
2. **字段加权**：`bm25(eid 10.0, inherit 4.0, text 1.0)`，Id 命中权重最高（问的是"哪个祝福"时 Id 最准）。
3. **术语扩展**：中文提问先过 `term_map.json`（`宙斯→Zeus`、`祝福→Trait/Boon`、`银颅→Skull`…），把中文说法换成游戏内英文术语再并查。
4. **噪声剥离**：剥掉「怎么 / 如何 / 有哪些 / 请问」这类口语成分，避免命中大量无关对话行。
5. **语言优先级**：`zh-CN > en > zh-TW`，其余语言整体下沉（内容仍在库里，需要时才翻）。
6. **代码侧**：从问题里抽英文标识符 + 术语，查 `symbol` 表拿 `文件:行号`，给出可核验的源码位置。

---

## 6. 重建 / 更新

游戏更新后（Steam 打完补丁）：

```powershell
python hades-kb\tools\rebuild.py --full
```

约 6~10 分钟（取决于磁盘）。`raw/` 会按白名单重新采集，排除清单记录在 `index/excluded.json`。

---

## 7. 收录边界

**收**（逻辑与内容）：
- `Scripts/*.lua` —— 全部游戏规则、数值、AI、逻辑、UI 流程
- `Game/Text/<lang>/*.sjson` —— 全部语言的显示名、描述、提示、图鉴、字幕、歌词、补丁说明
- `Subtitles/<lang>/*.csv` —— Hades I 的对话字幕（带说话人/场景/备注）
- `Game/Obstacles|Projectiles|Units|Weapons/*.sjson` —— 单位与武器的数据定义
- `Maps/*.map_text` —— 关卡文本定义
- `Mods/` —— 已装的 Mod（Lua 源码与元数据）

**不收**（美术 / 音频）：
- `.bik` / `.bik_atlas`（Bink 视频，两作共 10.1 GB）
- `.pkg` / `.pkg_manifest`（纹理与特效包，7.5 GB）
- `.xnb` / `.remap`（字体位图）
- `.sdb` / `.gpk` / `.lz4`（Granny 动画骨架与网格）
- `.bank` / `.fsb`（FMOD 音源）
- `.shader` / `.frag` / `.vert`（着色器）
- `.thing_bin`（场景摆件二进制）
- `.sga`（动画帧数据）
- `Game/Animations/*`（动画定义，只描述美术帧）

> 之所以连 `Game/Animations` 也排除：那批 sjson 里全是帧号、贴图名、音效路径，属于表现层而非规则层，留下只会污染检索结果。
