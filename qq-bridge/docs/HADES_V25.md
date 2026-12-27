# V2.5 群文件与通关截图

## 部署与查询

桥接保留原群白名单、暂停和 @ 规则。在 qq-bridge 下启用原有 brain-v2 后，按 state/hades-group.json 的群号加载以下本地文件。所有资料均留在本地或指定机器人实例，仓库没有附带群文件或模型。

| state/brain-v2/ 下的文件 | 用途 |
| --- | --- |
| runs-群号.json | 人工复核的历史截图，schema 25 和 runs 数组 |
| hall-群号.json | 名人堂已核验案例。enrich 按游戏、难度与时间补充历史记录，种子类型来自文件名 |
| guides-群号.json | 脱敏段落数组，每条含 game、title、section、text 和 obsolete |
| vision.json | 实时识图开关与本机模型路径。缺少此文件时，不启动视觉模型 |
| auto-群号.json | 自动识别的通关记录与近期图片指纹。保持与复核库分开 |
| vision-status.json | 模型状态、队列长度、累计入库数和本次运行计数 |

群聊中可 @ 杜莎问“名人堂盾三 64 热”“名人堂盾四 unseeded 最快”“统计名人堂各武器”“群文件弓二锤子怎么选”“查资料 盾四投弹手法”“哈2 旧版法杖攻略”“自动收录的通关截图”。具体武器和热度也可以触发案例检索。资料有版本限制，旧版不会被写入游戏事实库。二代历史攻略在明确查询攻略时可用，带旧版提示。

### 开启实时学习

在 Windows 主机上准备 Node.js、Windows PowerShell、System.Drawing 以及支持 Qwen3-VL 的 llama.cpp。模型目录包含 Qwen3VL-4B-Instruct-Q4_K_M.gguf 与 mmproj-Qwen3VL-4B-Instruct-F16.gguf，校验值见 scripts/vision_analyze.py。将以下示例按本机实际路径保存到 state/brain-v2/vision.json，重启桥接。

```json
{
  "modelDir": "D:/models/DusaVision",
  "executable": "D:/llama/llama-server.exe",
  "port": 18765,
  "gpu": false
}
```

模型绑定 127.0.0.1，凭据每次启动随机生成。CPU 模式为默认值，gpu 为 true 时需有 Vulkan0 设备。只下载目标群图片段内的 QQ 官方图片 URL，禁用重定向。每张上限 16 MiB，只处理宽至少 480、高至少 270、像素不超过 2600 万、宽高比至少 1.12 的 JPEG 或 PNG。等待队列上限 32，满载会丢弃并计数。图片以管道传递，不在实时模块落盘。QQ、OneBot 自己的缓存按其配置管理。

整图和右侧结算栏须识别出相同的难度和通关时间，且有通关标题。武器与祝福按已有词表过滤，不采用用户昵称等任意模型文本。按内容指纹及游戏、难度、时间防重。新图暂不自动推断镜子和契约，已核验历史数据可查询这些字段。失败时不自动发群消息。模型仍可能误判，尤其是裁切、模组和外语界面。自动数据可在停服后单独复核，再重启。停用识图可先备份并移出 vision.json，重启桥接。

## 批量资料处理

以下为固定版本资料的本地整理工具，不应在新版本资料上照搬文件序号、样本编号或人工校正表。请在独立工作目录操作并复核结果。准备 Python 3.12、Pillow、numpy、requests、python-docx、python-pptx、PyMuPDF、olefile。所有路径相对仓库根目录。运行前先按实际来源设置环境变量，不能把原始数据、标识符和本地授权配置提交到仓库。

- 文档使用 scripts/docs_extract.py（位于 qq-bridge 内）。设置 HADES_REDACT_TERMS 为以竖线分隔的署名与隐私排除词。脚本包含本资料版次的特定拆分规则。纯外部链接不自动抓取。
- 图片使用 ocr_prepare、ocr_old、ocr_doc、ocr_improve 和 Windows 中文 OCR 脚本 ocr_lines.ps1。图鉴的内嵌图需先放在 state/materials/doc_images 下。结合人工复核条目编制 ocr.json，见 ocr_compile.py。package-guides.py 汇总脱敏段落。
- 名人堂使用 hall_vision.py 识别，再用 hall_crop.py 等工具检查原图。人工核对清场时间及画面可见祝福后才可运行 hall_pack.py。hall_times.txt、hall_boons.txt 等校对稿不入库。名人堂数据按截图统计，不能用于计算玩家胜率。
- 历史批处理以 NERONET_HOME（含 config 和 data 的数据目录）、HADES_GROUP、HADES_ACCOUNT、HADES_SEQ_FIRST 和 HADES_SEQ_LAST 为输入。vision_index.py 针对已关闭且写入完成的消息库。vision_fetch.py 和 vision_refresh.py 仅在授权的 QQ 会话和网络下使用，后者需要本机 get_msg 权限。vision_analyze.py、vision_finish.py、vision_pick.py、vision_review.py、vision_confirm.py 和 pack-runs.py 是离线识别与复核工具。首次快照包含模板所用的图片索引，换数据集时要重选模板和对应编号。切勿使用库内的示例编号推断新图片。
- 审核匿名 JSON 后再单独放到机器人对应的群号文件。部署时先备份旧模块和本地数据。按需重启桥接，检查视觉状态、端口和 QQ 会话。不要把原图、文件名、身份信息或原始 OCR 结果当知识导入。

## 验证

在 qq-bridge 目录执行 node src/hades-live.test.js 和 node src/hades-runs.test.js 可离线测试。前者追加三个参数（原历史 runs JSON、名人堂 JSON、攻略 JSON）可对本次基线做整体验证。后者可追加原 86 局历史包路径。测试不调用 QQ 发送接口。
