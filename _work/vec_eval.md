# 向量检索实测报告 · Hades 杜莎 bot

> 2026-11-27 ｜ bge-m3（1024 维，fp16）+ FAISS HNSW ｜ 对照对象：现网 `kb.py` 的 FTS5

---

## 一、做了什么

| 项 | 值 |
|---|---|
| 模型 | `BAAI/bge-m3`（多语言，1024 维，568M 参数） |
| 编码条目 | **89,514 条**（zh-CN 47,845 + en 41,669，去重后 49,499 个概念） |
| 编码耗时 | **156 秒**（RTX 5060 Laptop，fp16，batch 32） |
| 索引 | FAISS HNSW，M=32，IP 度量，构建 39.6s，落盘 372 MB |
| 单次检索 | 27 ms（含 query 编码），FTS5 对照 17 ms |
| 评测集 | A 组 546 条（答案唯一，源 `recipe_lib.json`）；B 组 20 条（真实群聊问法） |

向量库产物：`hades-kb/index/vec.npy`（174 MB）、`vec.hnsw`（372 MB）、`vec_meta.jsonl`（20 MB）。
构建脚本：`hades-kb/tools/build_vec.py`。

---

## 二、A 组：定量（546 条，答案唯一）

| 方法 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|
| 现有 FTS5 | 19.2% | 35.9% | 44.1% |
| bge-m3 纯向量 | 47.1% | 74.5% | 85.3% |
| RRF 混合 1:1 | 46.9% | 77.5% | 85.3% |
| **RRF 混合 1:2（推荐）** | **48.5%** | **77.3%** | **86.4%** |

- 向量独有救回 **245 条**，FTS5 独有救回 **20 条**，两边都漏 60 条
- 混合权重扫描结论：`fts:vec = 1:2` 最优；再往向量偏（1:4）开始掉，往 FTS 偏（2:1）R@1 崩到 40.7%

**最典型的漏召**
| 问法 | 正确答案 | FTS5 | 向量 |
|---|---|---|---|
| 亚瑟形态 | `SwordConsecrationTrait` | 首条撞到 `GameStats_Aspects`，正确条目出 top10 | #3 |
| 关羽形态 | `SpearSpinTravel` | 同上 | #2 |
| 路西法形态 | `GunLoadedGrenadeTrait` | 同上 | **#1** |
| 吉尔伽美什形态 | `FistDetonateTrait` | 同上 | **#1** |
| 水仙花平原泉水房间 | `AsphodelReprieve` | 只撞到 `FountainPlural` | **#1** |
| 极限措施 | `HadesEMFight` | 完全无结果 | #2 |

根因在 `kb.py:238`：

```python
rows = [r for r in rows if r["score"] >= top * 0.55 and r["hits"] >= 2]
```

「亚瑟形态」去噪后只剩 2-gram `亚瑟 / 瑟形 / 形态`，实际只有 `亚瑟` 一个能命中，`hits >= 2` 直接把它砍了。**单词类问法系统性漏召**，这不是调参能救的——放宽门槛就会把整个对话语料放进来。

反过来 FTS5 也有它的强项（20 条向量漏而它命中）：NPC 名、精确道具名（`金 dust`→`CardUpgradePoints`、`卡戎`→`NPC_Charon_01`）。所以是混合不是替换。

---

## 三、B 组：真实问法（线上日志原文）

| 问法 | 现有 FTS5 首条 | 混合检索首条 | 判断 |
|---|---|---|---|
| Boss房间 伴偶 不能召唤 禁用 | `Boss`（只抓到 Boss 这个词） | **`AssistNotAvailable`「召唤 不可用！」** | 向量完胜 |
| 杖1特攻打特效还是物理 | **无结果** | `Attack3`「特技」→ `Objective_WeaponStaffBall` | 向量救回，且正是群里抱怨"取不到"的那条 |
| 盾3盾2写反了 | **无结果** | `ErisField_0315` | 弱命中 |
| 剑3 | **无结果** | `SwordWeapon_Short`「剑」 | 域对，编号没解 |
| 哈迪斯2 塔罗牌 提高祝福稀有度 影响赋能祝福概率 | `Rarity` | `ForceDionysusBoonTrait_Inactive` | 都一般 |
| 双重祝福 | `Boon_Duo` | `Boon_Synergy` + `Duo` | 打平 |
| 奥德修斯 伴偶 升级 好感 | `Credits_CastTitle_Odysseus`（演职员表） | `Melinoe_0475`（剧情台词） | 都跑偏 |

**结论**：口语 / 黑话 / 长句描述类问题，向量明显更懂；**但"盾3""剑3""杖1"这种编号指代，纯文本向量也解不了**——"3" 在向量里没有"第三形态"的语义。这块必须靠规则层做数字→形态的映射，再喂给两路检索。

---

## 四、三个必须记住的结论

1. **收益是真的，但不能只上向量。** 纯向量 R@10 到 85.3%，可它丢了 20 条 FTS5 能命中的精确条目，还会在"盾3/盾2"上混淆——这正是你们之前被用户投诉的那个错。混合 1:2 是当前最优解。

2. **FTS5 的 `hits>=2` 门槛要单独修。** 这是「亚瑟形态」这类单词问法系统性漏召的直接原因，跟向量无关，改一行条件就能验证。

3. **融合权重敏感。** 1:2 到 1:4 之间 R@5 只差 0.7pt，但 2:1 时 R@1 掉 8pt。别凭感觉调，用 `tools/eval_sweep.py` 跑一遍。

---

## 五、落地成本（已实测）

- **本机建库**：156s 编码 + 40s 建索引，一次性
- **VM 环境**：`nvidia-smi` 查到 **RTX 4090 24GB**，比本机更强，跑这个毫无压力
- **常驻内存**：模型 fp16 约 1.1 GB 显存 + HNSW 372 MB（可移到显存）
- **单次额外延迟**：+10 ms（27 vs 17 ms），QQ 场景无感
- **游戏更新后重建**：`python tools/build_vec.py` 全量 3.5 分钟

---

## 六、产物

```
hades-kb/
├─ models/bge-m3/                     # 模型权重 2.2 GB
├─ index/
│  ├─ vec.npy                         # 89,514 × 1024 float16
│  ├─ vec.hnsw                        # FAISS HNSW 索引
│  └─ vec_meta.jsonl                  # 与向量一一对应的条目元数据
└─ tools/
   ├─ build_vec.py                    # 建库（可重复跑）
   ├─ hybrid_search.py                # 混合检索，可直接替换 kb.search_text
   ├─ eval_vec.py                     # A/B 两组评测
   ├─ eval_rrf.py                     # 三路对比
   ├─ eval_sweep.py                   # 权重 × 过滤扫描
   └─ dl_multi.py                     # 16 线程分片下载（hf-mirror 单连接限速时用）
```

---

## 七、下一步（按性价比排序）

1. **修 `kb.py:238` 的 `hits>=2`**——不动向量也能先捞回一批
2. **接混合检索**：把 `hybrid_search.HybridKB.search()` 换到 `kb.answer()` 里，权重 1:2
3. **加编号解析层**：`盾3 / 剑3 / 杖1 / 矛2` → 具体 aspect 的 `Trait` id，作为强信号注入两路（这一层做完，B 组里那几条编号问法才真正解决）
4. **上 reranker**（`bge-reranker-base`，召回 50 条精排到 6 条），预计再收 5~8pt
5. **拿这批 query 微调**：现在有 136 条真实问法 + 546 条合成问法，够跑第一轮对比学习
