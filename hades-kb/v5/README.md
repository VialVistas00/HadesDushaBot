# 杜莎知识库 V5

远端服务以 D:/hades-kb/v5 为数据目录。原 7B 权重、LoRA 和 v4 目录均保留。V5 的接入点是 /v1/hades/ask。模型先判断游戏相关性，知识库再匹配版本、实体和问题类型。没有覆盖的问法仍可能进入旧检索。dusa-topic.txt 为语义分类提示，单独存放于远端 D:/models。

## 构建

在 hades-kb 下用 Python 运行以下命令。build.py 会重写 v5 的派生数据，不修改游戏源文件。

    python v5/build.py
    python v5/verify_sources.py
    python v5/test_kb.py

构建依赖 raw/、data/aspects_full.json、index/recipe_lib.json 及用于历史审计的 train/train_v3.jsonl。static_lua.py 仅读取静态表，expand_kb.py 生成祝福、武器、人物和地表资料，reviewed.py 补充人工核对的说明。sources.json 用于检查引用文件与构建时的版本是否一致。游戏更新后手工条件和行号也要重新核对。

## 覆盖与限制

dynamic_audit.json 逐条记录原来的 613 条缺口。numeric 表示程序在输出中检测到数字且有额外来源，text 表示清理图标等得到的文字，reviewed 表示另行核对的参数或内容，summary 只说明可核实的机制，deferred 不用于作答。分类统计不能当作精确数值正确率。基础值不替代当前存档的成长、随机数和局内加成。解析器不执行 Lua。遇到多目标、不同版本或条件冲突时优先检查 cards.json 的 sources 与原始脚本。

双重祝福的 groups 是每组至少一项。武器的 blocked 与 requires 分别是明确排除和专属条件，并不穷尽所有搭配。好感事件链目前整理了杜莎、墨纪、塔纳托斯、骷髅仔。验证用例只验证资料选取和部分事实，不代表真实群聊的总体准确率。

训练文件 train_v5.jsonl 和 validation_v5.jsonl 按实体和别名分组。使用 messages 监督助手段，NO_ANSWER 代表应静默。尚未用它们启动训练。

远端切换前备份位于 D:/models/hades_service.py.20261223-175419.bak。回退时先保存最新代码，恢复备份后只重启 HadesSvc，确认 8090 健康接口。分类提示的旧版另存为 dusa-topic.txt.before-surface。

## 本地补充回答

远端 D:/models/hades_service.py 在语义判定通过且没有非空直答时调用 v5/dusa_fallback.py。使用同一个本地模型，临时停用专用 LoRA 进行检索改写、回答和复核。生成最多两次。回答类型为 local-advice、local-synthesis、local-evidence 或 unconfirmed。没有查到证据的通用建议及无法确认的提示可通过桥接；旧版标为废弃或无效的项目继续静默。没有给普通群聊开放新权限。桥接对问答接口的等待上限为 150 秒。复核使用同一个模型，不能消除全部误答。

运行 python v5/test_fallback.py 检查路由与复核逻辑。服务切换前备份为 D:/models/hades_service.py.20261223-180507.bak，桥接备份为 C:/qq-bridge/src/bridge.js.20261223-180710.bak。
