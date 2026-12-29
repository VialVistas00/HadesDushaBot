# 杜莎视频学习器 V3.10

这里保存 Windows 虚拟机上运行的学习器源码与经过核对的打法。运行数据、原始视频、分段笔记、作者说明缓存、账户配置、模型权重及截图不进 Git。

本地回归测试使用 python -B -X utf8 run_tests.py。部署时跳过 run_tests.py 和 tests 目录。

## 更新已有部署

1. 等待学习器在断点处退出。可在运行目录创建 stop35 和 pause，确认 DusaVideoStudy33 已停止，再备份整个运行目录。切勿用仓库覆盖线上 state。
2. 将本目录的 Python、JavaScript、PowerShell 和三个 JSON 文件复制到现有 qq-bridge/state/v33。入口是 continuous.py。保持目录层级，脚本相对该路径寻找 src、游戏数据和本地模型。保留原有 v38、v39、full、decoder、进度与已核实卡片。这个快照供已有环境升级，空目录缺少历史证据和复核基线。
3. 检查 Python 3.13、Node.js、psutil、requests、NumPy、Windows PowerShell、系统简体中文 OCR、PyAV、Pillow、sherpa-onnx 和模型文件。下载目录和已有游戏来源应与部署路径一致。核对 manifest38.json 的本机游戏文件指纹。
4. 在部署的工作目录运行 `node qa39.mjs` 核对候选问答。使用 `node qa39.mjs --live` 核对线上数据，发送端已替换为模拟函数。确认无误后移走暂停标记，恢复原有计划任务。不要重复启动 worker.py。
5. 用 `python -B inspect37.py` 检查断点与预取交接。检查 status.json、heartbeat.json 和 v39/published.json 核实学习器与发布进度。

## 内容审核

学习范围固定为 Mysterra 的公开哈迪斯投稿。source39.py 和 mine39.py 用于历史重分析。review39.py 对新增视频按六个问题提取，ground39.py 核对支撑证据，coach39.py 组织回答。profiles39.json 保存核实过的方案，未经确认的模型建议仅存为候选。脚本使用 Python 断言进行部分完整性检查，请勿启用 -O。旧版操作记录见 [V3.7 流水线](../docs/HADES_V37.md) 和 [V3.8 纠错报告](../docs/HADES_V38.md)，现有打法见 [V3.9 实战手册](../docs/HADES_V39.md)。
