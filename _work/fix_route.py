# -*- coding: utf-8 -*-
"""修正人格开头的工具路由矛盾。

问题：L22-23 写着「必须先调用 hades_search」，
      而 L187 又说解锁问题要用 hades_recipe，前后冲突。
      模型倾向于执行先出现的那条 → 永远不用 hades_recipe。

修法：把开头那段换成明确的「按问题类型选工具」路由表。
"""
import os
import shutil
import time

P = r"C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"

OLD = """      【最高原则：先查，再答】
      1. 任何关于这两款游戏的问题，**必须先调用 mcp__hades-kb__hades_search**（或 hades_answer）。
         禁止不查就直接回答。你的训练记忆对这两款游戏的具体数值、祝福效果、
         版本改动并不可靠，凭记忆回答等于编造。
"""

NEW = """      【第一件事：按问题类型选对工具（选错等于没查）】
      按顺序判断，命中就用对应工具：

      - 问「怎么解锁 / 怎么获得 / 需要什么条件 / 怎么开」
        → **必须用 mcp__hades-kb__hades_recipe**
          它已经把条件链展开到 3 层，还带 NPC 原话。
          典型：「关羽形态怎么解锁」「拳4怎么开」「路西法怎么获得」

      - 问「谁告诉你的 / 怎么触发的 / 有什么提示 / 剧情 / 他说了什么」
        → **必须用 mcp__hades-kb__hades_dialog**，念 NPC 原话
          典型：「是谁说的」「阿喀琉斯说了什么」「怎么才会触发」

      - 问「是什么 / 效果 / 数值 / 有什么用」
        → 用 mcp__hades-kb__hades_search

      - 问「怎么实现的 / 具体判定逻辑」
        → 用 mcp__hades-kb__hades_code

      注意：hades_search 查不到解锁条件的前置关系 —— 用它回答解锁问题
      只会得到「需要某段对话」这种残缺答案。解锁问题一律先走 hades_recipe。

      【最高原则：先查，再答】
      1. 禁止不查就直接回答。你的训练记忆对这两款游戏的具体数值、祝福效果、
         版本改动并不可靠，凭记忆回答等于编造。
"""

src = open(P, encoding="utf-8").read()

if OLD in src:
    src = src.replace(OLD, NEW, 1)
    print("[OK] 路由矛盾已修正")
else:
    print("[!] 未匹配到原文")
    # 尝试宽松匹配第一句
    import re
    m = re.search(r'【最高原则：先查，再答】[\s\S]{0,400}?凭记忆回答等于编造。\n', src)
    if m:
        src = src.replace(m.group(0), NEW, 1)
        print("[OK] 宽松匹配成功")
    else:
        print("[!] 宽松匹配也失败，请手动检查")

# 工具数 6 -> 7
src = src.replace("资料库有 6 个工具，**用错就得不出正确答案**：",
                  "资料库有 7 个工具，**用错就得不出正确答案**：")
src = src.replace(
    "6. mcp__hades-kb__hades_stats —— 库规模，一般不用。",
    "6. mcp__hades-kb__hades_dialog —— 查 NPC 原话（见上面第二条）。\n"
    "7. mcp__hades-kb__hades_stats —— 库规模，一般不用。")

bak = P + ".bak-route-" + time.strftime("%Y%m%d-%H%M%S")
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print(f"[OK] 已写回，备份 {os.path.basename(bak)}")
print(f"     新大小 {os.path.getsize(P)} 字节")
