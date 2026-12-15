# 混合检索接入说明（2026-11-27）

## 现在线上跑的是什么

```
QQ 群
  ↓
qq-bridge（OneBot / DSH）
  ↓  mcp__hades-kb__hades_search
hades_kb_mcp.py（stdio MCP，VM 上 pid 常驻）
  ↓  HTTP 127.0.0.1:8137，Bearer vmdev
hades_kb_server.py（计划任务 HadesKB 托管）
  ↓
kb.KB.answer()
  ↓
_retrieve()  ← 本次改动在这里
  ├─ HybridKB.search()   FTS5（BM25）+ bge-m3 向量，RRF 融合，权重 fts:vec = 1:2
  └─ 任一步失败 → 自动回落 search_text()（纯 FTS5，行为同改前）
```

**关键点：MCP 那一层没动。** `hades_kb_mcp.py` 只是 HTTP 客户端，所以 bridge / DSH 都不需要重启。

## 改了哪些文件

| 文件 | 改动 |
|---|---|
| `kb.py` | `answer()` 改走 `_retrieve()`；新增 `_hybrid_backend()`（懒加载 + 失败自动回落）、`hybrid_status()`（诊断） |
| `tools/hybrid_search.py` | 新增。混合检索实现：线程内独立 sqlite 连接、GPU 编码串行化、zh-CN 正文回填、非偏好语言降权 |
| `hades_kb_server.py` | 启动时预热混合检索（模型 + 索引），否则第一个提问要等 14 秒 |
| `tools/build_vec.py` | 新增。重建向量库（游戏更新后跑一次） |
| `tools/eval_*.py` | 新增。评测与调参脚本 |

向量资产（VM 上）：
```
D:\hades-kb\models\bge-m3\          2.2 GB   模型
D:\hades-kb\index\vec.npy           175 MB   89,514 × 1024 float16
D:\hades-kb\index\vec.hnsw          372 MB   FAISS HNSW（IP 度量）
D:\hades-kb\index\vec_meta.jsonl     20 MB   与向量一一对应
```

## 运维命令（VM：HPCT@192.168.122.129）

**重启服务**
```powershell
schtasks /end /tn HadesKB
schtasks /run /tn HadesKB
```
启动到可用约 **14 秒**（CPU 上加载 bge-m3）。健康检查：
```powershell
curl http://127.0.0.1:8137/health
```

**看日志**
```powershell
Get-Content D:\hades-kb\_work\kb.out -Tail 20   # 启动时会打印"混合检索已就绪/未启用"
Get-Content D:\hades-kb\_work\kb.err -Tail 20
```

**一键回滚到纯 FTS5**

改 `C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml` 第 131-135 行的 env 块，加一行：
```yaml
          HADES_KB_HYBRID: '0'
```
然后重启服务。启动日志会写 `混合检索未启用，退化为纯 FTS5：已按 HADES_KB_HYBRID 关闭`。

改代码层面的回滚不需要——`_retrieve()` 在向量库缺失、模型加载失败、检索报错三种情况下都会自动回落到原 `search_text()`。

**游戏更新后重建向量库**（本地做完再传，VM 上没有 `entries.jsonl`）
```powershell
cd D:\数据文件\项目\Hades杜莎bot\hades-kb
python tools\build_vec.py                       # 约 3.5 分钟（RTX 5060）
# 打包传 VM
tar -cf ..\_work\deploy_vec.tar models\bge-m3 index\vec.npy index\vec.hnsw index\vec_meta.jsonl
scp ..\_work\deploy_vec.tar HPCT@192.168.122.129:C:/Users/HPCT/
ssh HPCT@192.168.122.129 "cd /d D:\hades-kb && tar -xf C:\Users\HPCT\deploy_vec.tar"
# 然后重启服务
```

## 已知限制

1. **编号指代没解**。「盾3」「剑3」「杖1」这类，向量和 FTS5 都只能定位到"盾/剑/杖"这一层，到不了"第三形态"。要解决得加一层 `盾3 → ShieldBeowulfAspect` 的规则映射，目前没做。
2. **CPU 推理**。VM 上 torch 是 CPU 版（`torch 2.15.0+cpu`），单次 query 编码 40~170 ms。VM 有 4090，想上 GPU 需要重装 `torch --index-url https://download.pytorch.org/whl/cu128`，代码不用改（`use_gpu` 自动探测）。
3. **启动慢 14 秒**。模型加载时间，一次性。计划任务是 `onstart`，VM 重启后自动恢复。
4. **服务由计划任务托管**。原来 SSH 里 `Start-Process` 起的进程会随会话断开被杀（Windows job object），所以改成 `schtasks`，任务名 `HadesKB`，SYSTEM 账户。

## 验收过的链路

| 层 | 测试 | 结果 |
|---|---|---|
| 模型 + 索引 | `vm_verify.py` | 加载 2.7s，检索 46~65ms |
| HTTP | `vm_http_check.py` | health 200，token vmdev 200 / localdev 401 |
| MCP | `vm_mcp_check.py` | hades_search / hades_answer 均 isError=False，返回 zh-CN 原文 |
| 端到端 | 4 条真实问法 | 全部命中，97~162 ms |

对照效果（同一 query）：

```
Boss房间 伴偶 不能召唤 禁用
  改前 FTS5  →  Boss                          （只抓到"Boss"这个词）
  改后混合   →  AssistNotAvailable「召唤 不可用！」
                UnknownLegendaryAward_Locked「置放此处的伴偶尚不可用」

杖1特攻打特效还是物理
  改前 FTS5  →  无结果
  改后混合   →  Attack3「特技」→ SpecialSet「按 X 施展武器特技…」
```
