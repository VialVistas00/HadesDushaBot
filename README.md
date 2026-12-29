# Hades 杜莎 QQ Bot

Hades / Hades II 知识库、QQ 桥接服务和部署运维脚本的进度快照。

## V3.15 · 群聊玩法记忆

杜莎可以关联群友的连续发言和引用，区分个人推荐、反对意见与多人共识。询问“群友最近刀三怎么玩”可查询近期讨论。记忆写入在独立线程进行，来源校验和统计在本机运行。主动补答默认关闭。

详见[群聊记忆配置与验证](qq-bridge/docs/HADES_V315.md)。公开仓库不包含群消息、私有记忆库或运行配置。

## V3.14 · 回复路径与模型复核

杜莎会先核对游戏代数、武器形态和祝福槽位，再检索机制与操作建议。支持短追问、纠正问法、视频教学总览，以及大拇指和摇食指评价。后台定向补答默认关闭。

- [模型接口与回归测试](qq-bridge/docs/HADES_V314.md)
- [回复与评价](qq-bridge/docs/HADES_V313.md)
- [待办队列和隐私](qq-bridge/docs/HADES_V312.md)

第 114 轮保留原质检提示词，修正封镜与剧情判定。第 115 轮的资料选择器只存放在 `experiments/selector`，尚未通过独立测试，不参与正式服务。仓库不包含私人问答日志、待办数据、模型权重或登录配置。

在 qq-bridge 目录运行 `node --test src/*.test.js scripts/*.test.mjs` 和 `python -B -X utf8 video-learning/run_tests.py`。Python 测试使用临时目录，需安装 Pillow、NumPy、psutil，并可选安装 FFmpeg。学习器部署时按 [部署说明](qq-bridge/video-learning/README.md) 使用配套文件，保留原有运行目录和数据。

## 历史版本

[杜莎 V3.9 实战手册](qq-bridge/docs/HADES_V39.md) 收录 44 套打法，覆盖操作、选择理由、成型时机、替代方案与风险。虚拟机已完成首批 53 条视频、1,019 段笔记的重新分析。参见[视频学习器与部署说明](qq-bridge/video-learning/README.md)和[图标识别补充说明](qq-bridge/docs/HADES_V31_PANELS.md)。

## 早期版本

[杜莎 V3.1 主动复习与两代图标识别](qq-bridge/docs/HADES_V31.md) 已在指定群启用。杜莎空闲时按记忆间隔复习资料卡，普通查询默认跳过已标记的旧版攻略。发一张通关图并 @ 杜莎说“识别配置”，也可在 15 分钟内引用原图。两代均可辨认可见的祝福与强化，一代可读部分契约和镜子，二代可读武器形态与已用悟性。无法确认的字段留空，自动识别会单独标注。

[杜莎 V3.0 回答复核与自动优化](qq-bridge/docs/HADES_V3.md) 已接入 Windows 桥接的指定群。群聊继续只在 @ 机器人时回复，私聊只接受管理员。游戏机制优先从 [V5 的 1,173 张资料卡](hades-kb/v5/README.md) 及已核对的脚本中检索，配装和玩家经验来自 [群攻略及 V2.5 实战案例](qq-bridge/docs/HADES_V25.md)。

V3 在发送前核对问题与证据，发送后关联反馈并复查匿名错题。只有通过历史回放和合成回归的检索偏好可以自动生效。回复降级时可自动回退，不自动改写游戏机制、模型权重或 QQ 权限。问答仍使用本地 Qwen2.5-7B-Instruct 与 hades-lora-v3，独立复核复用本地 Qwen3-VL。私有资料、聊天记录和运行状态不随源码发布。

[Windows 运行文件与验证方法](deploy/windows/README.md) · [训练集](hades-kb/v5/train_v5.jsonl) · [验证集](hades-kb/v5/validation_v5.jsonl)

## 仓库内容

| 目录 | 内容 |
| --- | --- |
| `hades-kb/` | 知识库服务、检索引擎、数据、评测、微调与蒸馏脚本；方法文档及 HTML／API 工具 |
| `qq-bridge/` | NeroNet 适配版桥接服务；含 `hades-qa` 人格预设、工具限制和原项目文档 |
| `_remote/` | 部署到远端服务器所用的 Shell 脚本、服务配置与运维操作 |
| `_work/` | 对话质检、知识补全、混合检索、集群处理与回归测试脚本、文本记录 |
| `_ref/` | 第三方参考项目与手册；保留其原有目录结构 |
| `_tools/`、`_dl/`、`_upload/` | 连接辅助脚本、临时下载和上传记录 |

- 项目部署：[杜莎 QQ Bot 部署文档](部署文档.md)
- 另一套部署记录：[Hades 机器人部署文档](DEPLOY_README.md)
- 知识库方法、当前缺口和巡检：[方法论](hades-kb/KB_METHODOLOGY.md)、[知识缺口](hades-kb/GAP_HANDLING.md)、[每小时巡检](hades-kb/HOURLY_AUDIT.md)
- 知识库混合检索与部署：[混合检索部署](hades-kb/HYBRID_DEPLOY.md)、[深度挖掘](hades-kb/DEEP_MINE.md)
- 桥接项目：[桥接说明](qq-bridge/README.md)

> 这些是工作区文件的代码与进度快照，**不代表所有记录已经复现或当前服务器正在使用该配置**。原始工作区的本地 Git 子仓库与工作区记录分别保留在相应目录中。

## 数据和发布说明

源码、配置样例和脚本内的敏感字面量在**上传副本**中替换为 `REDACTED_PLACEHOLDER`、`REDACTED_BEARER` 或 `sk-PLACEHOLDER`。原始工作区文件没有改动。部署前请使用你自己的环境变量和管理密码，不要把生产凭据写入仓库。完整的部署凭据不在仓库中。

为减小克隆体积，普通 Git 保存代码、文档和这轮快照中有代表性的知识库资源。大型参考二进制、模型权重、预构建索引、重复打包文件和工作机缓存按下表归档；需要这些资源时使用完整快照归档，不要将未脱敏的本地原件推送到公开位置。

| 资源 | 归档方式 |
| --- | --- |
| `hades-kb/models/`（向量模型及分词器） | 工作区完整快照包 |
| `hades-kb/index/`（SQLite、向量索引、条目与符号表） | 工作区完整快照包 |
| `_ref/neronet/`、`_ref/neronet-x64/` 和 `_work/from-aliyun/` | 可通过上游或部署来源恢复，按需使用归档 |
| `_work/deploy_vec.tar`、`_work/hades-kb.tar.gz`、打包文件 | 打包副本，保留在快照归档中 |
| `node_modules/`、`__pycache__/`、登录截图、空登录文件 | 可由依赖管理器生成或属于临时缓存，不放进代码仓库 |

大型文件放在 [GitHub Releases](https://github.com/VialVistas00/HadesDushaBot/releases) 的快照附件中。只读发布包包含上述大型资源（若存在）；模型与数据集的具体许可证按其各自原始声明处理。克隆代码后可通过 Node／Python 安装依赖，并在知识库目录按需要运行重建工具。

本地工作区另见 `WORKSPACE_SYNC.md`（若本次快照已生成）。
