# hades 项目 · 超算侧文件说明

> 2026-11-27 整理。本目录只放 **hades 机器人训练**相关的文件。

## 目录结构

```
~/hades/
├── train/                    训练工程
│   ├── train_clean.jsonl     1003 条 SFT 数据（已去重，出处 100% 可核验）
│   ├── persona.txt           杜莎人格 194 行（和线上 DSH profile 里那份一致）
│   └── train_qlora.py        QLoRA 训练脚本（4bit + LoRA，只对 assistant 段算 loss）
├── scripts/                  一次性运维脚本
│   ├── hades_setup.sh        装 venv + torch cu121 + 训练依赖
│   ├── hpc_fixver.sh         修 transformers 5.x 的 NameError（降到 4.44.2）
│   ├── hpc_download.sh       早期用 hf-mirror 下模型（慢，1.6MB/s，已弃用）
│   ├── hpc_dl_modelscope.sh  改用 ModelScope 下模型（2~3MB/s，在用）
│   └── hpc_dl3b.sh           单独下 3B 备选
├── sbatch/                   SLURM 提交脚本
│   ├── hades_train.sbatch    训练作业（1 卡 4090，1h40m 上限）
│   └── hades_dl.sbatch       下载作业（失败过，被锁冲突搞死，留作记录）
├── logs/                     全部日志
└── models/  ← 见下，暂时不在这里
```

## 为什么 models/ 和 .venv-hades/ 还留在 ~ 顶层

| 目录 | 大小 | 为什么没搬 |
|---|---|---|
| `~/models/` | 15.6 GB | 下载进程正持有文件句柄在写，移走会让它写错位置 |
| `~/.venv-hades/` | 5.9 GB | venv 的 `activate` 脚本里硬编码了绝对路径，移动后整个环境失效 |

等下载结束、训练跑完后，可以把 `models/` 移到 `hades/models/`（`.venv-hades` 建议保持原位，
或者重建一次）。

## 环境状态

```
venv        ~/.venv-hades   python 3.10.12
torch       2.5.1+cu121     cuda True
transformers 4.44.2         peft 0.13.2  accelerate 0.34.2  bitsandbytes 0.43.3
```

装的时候踩过一个坑：默认装的是 transformers 5.x，`integrations/accelerate.py` 里
有个 `NameError: name 'nn' is not defined`，整个 import 链崩掉。锁到 4.44.2 才通。

## 数据来源

`train_clean.jsonl` 里每条都能追到游戏源码：

```
数值类 513 条   ← 从 Scripts/TraitData*.lua 抽字段（BaseValue / Cost / Duration …）
文本类 269 条   ← 游戏内官方文案（HelpText / CodexText / _NPCData 等）
解锁类 249 条   ← recipe_lib 里人工整理的条件链
```

训练集与评估集（`hades-kb/eval/`，162 条）已做去重，排除 28 条同问的。

## 关于 ~ 顶层其他目录（我没有动）

服务器上另有 7 个项目，都是你的，我一个文件都没碰：

| 目录 | 最后修改 | 说明 |
|---|---|---|
| `w05/` | 11-26 | 最新活跃 |
| `mybit-relay/` | 11-24 | relay_server.py / taskqueue.py |
| `iw_sim/` | 11-23 | 仿真分析 |
| `goldminer/` | 11-02 | |
| `w03-pivot/` | 10-30 | |
| `bug-survive/` | 10-19 | 真项目：.git + docker-compose + Dockerfile |
| `bug_survive/` | 10-19 | **不是项目**：12 个部署快照 tar.gz |

两处可以整理，但我没动：

1. **`bug_survive/` 是 `bug-survive/` 的部署归档**（12 个 `bug-survive-deploy-*.tar.gz`，
   全是 10-19 那天的快照）。看着像同一项目的两类东西，但它一旦挪进 `bug-survive/`，
   就会出现在那边的 `git status` 里变成未跟踪文件，污染仓库状态。所以留给人工决定。

2. **`home/` 是个空壳**（只有一层空目录 `home/cyp/`），像是误建的。

3. `probe_linux_game.sh` / `probe_linux_game2.sh` 是 11-23 探 sudo/i386 的临时脚本，
   和 `iw_sim/` 同一天，但归属不确定，没动。

4. `超算队服务器资源管理与Slurm使用指南.md` 是服务器自带文档（03-18），保持原位。
