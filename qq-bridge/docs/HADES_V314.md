# 杜莎 V3.14  本机模型与桥接验证

## 问句流转

1. 桥接检查群、提问者、权限和消息类型。评价、闲聊与游戏咨询走不同路径。评价页脚不进入检索和模型输入。
2. v311-play.js 与 v3-aspect-compare.js 识别一个明确的形态，保留代数、编号、无歧义形态名和问题其余部分。比较和难度不能偷换成单一武器编号。v314-query-path.js 重查时只改变客套词和已核对别名。
3. 模型服务的 POST /v1/hades/ask 调用 dusa_router.ask。dusa_query.py 读取与桥接同源的 48 个形态和 85 个主槽。可确定的机制和已校验问法直接查表；知识卡必须符合问题对象与属性。模型改写只辅助排序，不能凭空新增检索对象。
4. v314-binding.js 在回复进入候选列表前复核返回的 binding、游戏代数、武器、主槽和来源。v3-quality.js 与 v313-focus.js 在发送前检查条件与答复一致性。模型质检只是实用性信号，不能证明游戏数据正确。
5. v314-followup.js 仅为同一提问者已成功送达的特定主题设置短追问规则。详细追问保留流派，换话题不复用旧武器。原始回复和互动 ID 不进入汇总报告。

主动补答已按用户要求关闭。虚拟机 state/pending-v312.json 必须保持 enabled 为 false。不要把历史消息或回放问题放进发送队列。后台进度和游戏资料不应被发布目录覆盖。

## 复现检查

在 qq-bridge 目录执行下列本机测试。测试使用模拟发送。模型服务的审计脚本默认在子进程中载入 Python 路由，不调用线上服务。

~~~text
python -B -X utf8 scripts/local_audit.py
node scripts/v314-query-index.mjs --check
node scripts/v314-api-audit.mjs
node scripts/v314-kb-compat.mjs
node scripts/v314-paraphrases.mjs
node scripts/v314-bridge-audit.mjs
~~~

在 hades-kb/v5 目录运行 python -B -X utf8 -m unittest discover。更新形态或祝福名称后在 qq-bridge 运行 node scripts/v314-query-index.mjs 刷新共享词典，再重跑检查。

## 读报告

state/review-*/report.json 的 hour、day、week 中，modelPath 统计知识库调用次数。重试会产生第二条计数。桥接专项直答不请求服务，因而不计入这里。没有原始提示词、聊天内容、群号或账户。

| 标签 | 排查位置 |
|---|---|
| unrelated | 题域分类或输入边界 |
| ambiguous / scope | 代数冲突、歧义或不支持的限定 |
| no_cards / missing_field | 没有对象资料，或已有资料不支持所问字段 |
| generation_rejected | 生成或自检未通过 |
| binding_rejected | 模型返回的对象、主槽、代数或来源未通过桥接核对 |
| verified / generated | 服务候选通过绑定，后续仍需经过回复筛选 |

规则分为启发式分值。不能把 91 分当作 91% 的事实正确率，不能用固定题库通过率代替群内实际答对的比例。
