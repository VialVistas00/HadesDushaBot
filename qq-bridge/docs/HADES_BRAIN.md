# 杜莎群聊学习 V1 / V2


## 运行

- 配置 state/hades-group.json 为一个带双引号的群号，沿用原白名单。在 state/brain-v2/ 下放置 bge-small-zh-v1.5 模型目录并创建 enabled 文件，重启生效。Python 需安装 torch 和 transformers，可用 HADES_PYTHON 指定解释器。
- brain-status.json 标记加载中、就绪或规则降级。模型只走本地管道，模型异常时退回规则，后续有消息且距错误至少一分钟时重试。旧版 votes 数据不自动导入。上线前检查了线上无旧数据。
- 执行 node src/hades-brain.test.js 和 node src/hades-learning.test.js。从模型父目录运行 node <qq-bridge路径>/src/neural-test.js 使用临时目录进行真实模型测试，不走 QQ。

## 经验图谱

武器连接到一组搭配和适用条件，每条关系附带按匿名标识去重的支持或反对证据、固定理由标签和时间。同一人以最后一次表态为准。图谱单独保存在 state/brain-v2/graph-群号.json，不写入游戏事实库。标识使用本地密钥和 QQ 号计算，具有关联性，需保护整个 state 目录。新模块不持久化原话，原桥接和 QQ 自身的日志策略不变。

有引用时匹配 30 分钟内的消息，否则尝试跟随 90 秒内最近话题。最多保留 500 条引用索引。词典负责武器和搭配识别，明确语气优先走规则，其余用 BGE 与四类示例中心的相似度辅助判断。模型未进行参数训练。多话题、反讽、复杂条件可能误判。

@杜莎 群友弓二怎么玩
@杜莎 群里弓二高热酒特怎么配

展示近 90 天内最多五条相关经验。未注明条件与高热、低热、具体热度分开统计。双方均有人表态即有争议，单方 1–2 人为样本少，3–5 人为初步一致，6 人及以上为较一致。人数衡量一致程度，不能证明玩法或机制正确。过期证据查询时排除，写入、启动和每天清理。

## 历史经验检索

在 qq-bridge 目录下运行。群号配置、原始聊天、模型文件、候选证据和最终经验包均单独保管，仓库仅提供代码和模拟测试。

1. scripts/local-history.mjs 在本机校验 OneBot 账号后，按消息 ID 对指定群分页，输出统计及规则摘要。参数依次为 NeroNet 根目录、账号、群号、条数上限和等待秒数。脚本不保存聊天原文。scripts/summarize-history.mjs 用于另一路本地界面样本 scan.json。
2. scripts/mine-history.py 只读 NeroNet 的 messages.sqlite。参数为数据库文件和群号，先加 --dry 核对记录数。该版本按本次固定快照回放，换数据集时需同步调整序列范围、快照行数、打包批次和索引上限，隔离旧的 state/history-local 目录以免混用断点。Windows 本机使用 Python 3.12、D:/models/DusaExtract/runtime/llama-server.exe 和已校验的 Qwen3-4B-Q4_K_M 模型 joined.gguf。仅处理文字。
3. 本地人工核对候选编号对应的上下文，在 state/history-local/reviewed.txt 逐行填写“证据索引（逗号分隔）|游戏代数|标签（空格分隔）|脱敏改写”。执行 python scripts/pack-history.py，复查 experience.zip 仅含 experience.json。正则过滤不能代替人工隐私复核。
4. 把核验过的 JSON 单独放在 state/brain-v2/experience-群号.json，重启桥接。历史实战建议独立标注，不计入近 90 天实时票数。未安装经验包时保留原有问答路径。

运行 node src/hades-experience.test.js 可使用模拟数据。传入此次已审核的 55 条经验 JSON 路径可额外验证实际内容。运行 node src/hades-history.test.js 验证历史投票去重和跨群隔离。
