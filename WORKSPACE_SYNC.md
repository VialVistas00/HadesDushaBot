# 工作区同步说明

远端仓库：<https://github.com/VialVistas00/HadesDushaBot>（私有）。

本工作区原本不是 Git 仓库，目录内的桥接和参考项目各自保留自己的历史。为了在同步时不破坏这些历史与现有文件，本次先建立隔离发布副本，对发布副本中的明文凭据做脱敏后推送到 GitHub。本目录是随后建立的工作区 Git 仓库；`origin/main` 对应的快照包含一个 README 提交，之后的工作区版本会保留脱敏的本地文件。

## 资源边界

- `hades-kb/models/`、`hades-kb/index/` 属于生成物和大体积模型，不作为日常 Git 对象同步；对应快照在私有 Release 的资源压缩包中。
- `_ref/neronet/`、`_ref/neronet-x64/`、`_work/from-aliyun/` 为上游参考或打包副本；`_work/deploy_vec.tar`、`_work/hades-kb.tar.gz` 和 `_work/qq-bridge.tar.gz` 为打包快照。它们保存在本地，未放进日常 Git 历史。
- `node_modules/`、`__pycache__/`、依赖缓存、临时登录截图或临时上传文件不会提交。
- `_work/`、`_remote/`、`_tools/` 内的发布副本字面量已被替换为占位符。要执行部署脚本，请配置 `DEEPSEEK_API_KEY`、`ONEBOT_ACCESS_TOKEN`、`HADES_KB_TOKEN` 等运行环境变量或你的凭据管理工具；部署服务里的管理密码也应按新密码设置。

## 校验

本地版本备份位于 Git 仓库的 `origin/main`。后续需要同步时，在工作区执行 `git status`、`git add`、`git commit`、`git push`，不要强制用快照覆盖本地主开发目录。