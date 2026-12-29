# 杜莎 V3.10 实战追问

直接 @ 杜莎问「盾三慧特怎么玩」「盾四酒投没额外血石怎么办」「哈2战衣四怎么接特技」。同一位提问者可以在三分钟内再次 @ 杜莎追问「没拿到慧冲怎么办」「那打冥王呢」「出处呢」。如果对话里有多个可能的上下文，引用需要追问的那条回复。

本版把 V3.9 的 44 套复核方案接入日常问答。按明确的武器与流派匹配，优先回答操作、成型顺序、缺件过渡或首领风险。替代建议是练习参考。涉及具体热度、截图、游戏机制或群文件的查询保留原有入口。别名和问法由规则识别，不保证所有口语变体都能命中。

部署文件为 src/v310-coach.js、src/v310-profiles.json、src/v3-review.js、src/v3-feedback.js，测试为 src/v310-coach.test.js 与 scripts/v310-check.mjs。资料快照来自已审核的 44 套方案，新增案例需复核后更新该快照。虚拟机在原工作目录执行 node scripts/v310-check.mjs state D:/hades-kb/v5 可离线重测。升级前备份在 state/v310/prior。视频学习器与复习模块独立维护，版本号不跟随本次问答升级。

## 本地开发补充：视频知识库发布与恢复

以下是尚未部署的更新。运行环境仍使用原版本，更新时需要配套升级 Python 发布端和 Node 读取端。

- 发布程序先在 state/v33/v39 保存回滚副本和 publish.pending，再更新兼容文件，最后替换 answers.json。问答按单次请求读取同一代的分段卡和实战案例。原有关联卡和实时状态不属于这份事务。尚未创建快照的旧库可以继续读取原 JSON。
- continuous39.py 对应部署入口 continuous.py，learning39.py 对应 worker.py，strategy39.py 对应 extract38.py。与 review39.py、coach39.py 及 src/v32-video.js 配套使用。启动及审核前检查未完成的事务，即使图片处理正忙也应先恢复。手动发布使用 review39.py 的命令行入口，若 worker.lock 被占用，不要手动移除锁或重复发布。
- 若报 unverifiable publication backup，先保留整个工作目录和最后可用的 answers.json。按 publish.pending 里的文件摘要查找同一批原件，恢复损坏的 rollback-N.bak 后再重试。编号对应 verified35.json、approved.json、v39/published.json、v38/published.json，顺序从 0 开始。不可用不同批次的文件拼接，也不要直接删除事务标记。
- 在 qq-bridge 下运行 python -B -X utf8 scripts/test_publish39.py 可离线测试。用例在临时目录注入写入异常、进程中断、备份损坏和锁冲突，并通过真实 Node 子进程检索合成数据。结果不代表物理断电或磁盘损坏时仍能恢复。
