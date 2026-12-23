# Windows 在线版快照

| 仓库文件 | 当前部署位置 |
| --- | --- |
| models/hades_service.py | D:\models\hades_service.py |
| models/start_hades_svc.bat | HadesSvc 任务使用的启动脚本，工作目录为 D:\models |
| ../../hades-kb/v5/dusa-topic.txt | D:\models\dusa-topic.txt |
| ../../hades-kb/v5/ | D:\hades-kb\v5 |
| ../../qq-bridge/ | C:\qq-bridge |

保留本机 OneBot 和 DSH 配置、白名单及凭据。不要用示例配置覆盖现有配置。桥接使用 reserved2 模式。DusaToggle.ps1 从桌面快捷方式以管理员权限运行，仅切换 QqBridge 并检查依赖，保留 QQ 登录。脚本中的机器名校验与计划任务路径需在迁移时核对。

模型权重、LoRA、游戏原始资源、旧索引和本地配置不在本次提交中。重新部署时需要保留 D:\models 下的模型、D:\venvs\hades-infer 虚拟环境和 D:\hades-kb 下的原有检索资源。运行服务前请注意现有服务监听 0.0.0.0，兼容接口有本地调试日志，勿直接向公网开放。

从仓库根目录执行下列离线检查，无需 QQ 账号或 GPU。

    python hades-kb/v5/test_kb.py
    python hades-kb/v5/test_fallback.py
    node --check qq-bridge/src/bridge.js

在已部署的虚拟机上请求 http://127.0.0.1:8090/health，预期 semantic、local_fallback 和 mine 都为 true，cards_v5 为 1173。使用 POST /v1/hades/ask 传入 JSON 字段 question 可测试问答，不会向 QQ 发送消息。
