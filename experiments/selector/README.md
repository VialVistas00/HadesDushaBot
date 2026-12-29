# 离线资料选择实验

正式服务使用 hades-kb/v5 下的路由。此目录的 dusa_router.py 和 dusa_select.py 仅供离线验证。请保留目录隔离，勿覆盖线上文件。

在此目录运行测试前，将 PYTHONPATH 指向仓库的 hades-kb/v5 绝对路径。使用 python -B -X utf8 -m unittest test_dusa_select 和 node v314-selection-audit.mjs 进行检查。后者刻意模拟模型接受全部候选，存在误接时会返回失败。第二组独立测试尚未达到发布条件。
