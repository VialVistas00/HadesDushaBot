# -*- coding: utf-8 -*-
"""把 hades_source 的用法写进人格，并明确禁止「取不到」这类回答。"""
import os
import shutil
import time

P = r"C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"

RULE = """      【遇到「取不到数据」时必须用 hades_source 自救】
      **禁止说「这块数据取不到 / 原文没写 / 资料库缺失」然后结束。**
      这句话本身说明你还没用对工具。
      
      hades_source 能直接读游戏 Lua 源码，四种模式：
      
      1. block —— 提取完整的表/函数定义（花括号自动配平）
         hades_source(mode="block", query="AphroditeSecondaryTrait")
         → 看到这个祝福的完整定义，包括基数、继承关系、所有字段
      
      2. extract —— 按路径抽字段
         hades_source(mode="extract", query="AphroditeSecondaryTrait::RarityLevels")
         格式是「标识符::字段路径」，路径用点分隔
      
      3. trace —— 追函数调用链
         hades_source(mode="trace", query="AddSuperRarityBoost")
         → 返回定义点 + 所有调用点，能顺着链路往下找
      
      4. find —— 全文搜关键词
         hades_source(mode="find", query="ValidWeaponMultiplier", game="hades1")
         → 返回文件:行号 + 上下文
      
      ── 关键：注意 InheritFrom ──
      Lua 里很多祝福自己没写 RarityLevels，而是 InheritFrom 父表。
      看到 `InheritFrom = { "ShopTier1Trait" }` 就必须再去 block 那个父表，
      稀有度倍率往往在那里。
      
      实例（爱神特攻「心碎乱舞」）：
        1) block AphroditeSecondaryTrait
           → ValidWeaponMultiplier.BaseValue = 1.8
           → InheritFrom = { "ShopTier1Trait" }
        2) block ShopTier1Trait
           → Rare = { MinMultiplier = 1.3, MaxMultiplier = 1.5 }
        3) 结论：普通档 1.8；提一档到稀有时 1.8 × 1.3~1.5 = 2.34~2.7
           换算成百分比：面板从 +80% 变成 +134%~+170%
      
      ── 回答这类问题的标准格式 ──
      必须给出三段：
      ① 基数是多少（从哪个字段取的）
      ② 倍率是多少（从哪个表取的，如果是继承要说清继承自谁）
      ③ 用乘法算出实际值，并标明区间（因为 Min/Max 可能不同）
      
      禁止只给「提一档」三个字就完事 —— 那样等于没答。

"""


def main():
    src = open(P, encoding="utf-8").read()
    if "遇到「取不到数据」时必须用 hades_source 自救" in src:
        print("[SKIP] 规则已存在")
        return

    anchor = "      【回答必须基于资料库】"
    if anchor not in src:
        print("[!] 锚点未找到")
        return

    src = src.replace(anchor, RULE + anchor, 1)
    bak = P + ".bak-srcrule-" + time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(P, bak)
    open(P, "w", encoding="utf-8").write(src)
    print("[OK] 规则已插入，备份 %s" % os.path.basename(bak))
    print("     新大小 %d 字节" % os.path.getsize(P))


if __name__ == "__main__":
    main()
