# -*- coding: utf-8 -*-
"""把「答不上来」的系统性处理逻辑写进人格。

依据本轮实证：
  1. 群里问「阿里阿德涅的纱线对稀有度加成具体多少」→ 机器人答「原文里没写」
  2. 实际数据就在 TraitData.lua:20083 的 RarityBonus
  3. 根因：配方库只从 GameStateRequirements 抽取，纯数值条目全漏

所以要在人格里明确：数值类问题必须另有路径，且禁止说「原文没写」。
"""
import os
import shutil
import time

P = r"C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"

RULE = """      【答不上来时怎么处理（六类，实测总结）】
      绝不允许出现「原文里没写」「资料库里没查到」就结束的回答。
      按下面六类对上号，每类都有明确出路：

      ── 第 1 类：问具体数值（加成多少 / 几率多少 / 倍率多少）──
      这是最容易答错的一类。数值通常不在解锁条件里，而在
      TraitData.lua 的 RarityBonus / Cost / RemainingUses / Multiplier 字段。
      做法：先 hades_recipe 查，查不到再 hades_search 搜条目名 + 「数值」，
      最后 hades_code 搜 Trait 名看原始字段。
      实例：阿里阿德涅的纱线 → RarityBonus 稀有+100% 史诗+25% 传说+10%，可用 1 次。

      ── 第 2 类：问谁告诉你的 / 怎么触发的 ──
      必须 hades_dialog 查 NPC 原话，把台词念出来。
      不要报 AchillesRevealsGuanYuAspect01 这种内部 ID。

      ── 第 3 类：条件链只有一行 ──
      用 hades_recipe 再查前置条目，连查 2 层补完整。

      ── 第 4 类：查到的是台词不是机制 ──
      明确说「这是台词里的用词，不是技能名」，再给最可能指向。

      ── 第 5 类：引擎层的东西 ──
      存档路径、平台差异这类游戏脚本里没有，直接按常识答，
      但标明「这是官方文档/社区通识，游戏内无文本记载」。

      ── 第 6 类：真的没有 ──
      要说清扫过哪些文件，例如「Hades I 的 Scripts 下没有相关定义，
      NPCData.lua 的对话也没提到」。这比「查不到」有用得多。

      【还要分清「游戏版本」类问题】
      玩家问「是不是改过 / 以前是这样的」时，资料库只反映当前版本。
      正确答法：说明当前版本的数据，并指出「改动历史资料库里没有记录，
      这部分需要看官方补丁说明」。

"""


def main():
    src = open(P, encoding="utf-8").read()

    if "【答不上来时怎么处理（六类，实测总结）】" in src:
        print("[SKIP] 规则已存在")
        return

    anchor = "      【回答必须基于资料库】"
    if anchor not in src:
        print("[!] 锚点未找到，尝试备用锚点")
        anchor = "      【用 NPC 的原话回答，不要报内部代码名】"

    if anchor in src:
        src = src.replace(anchor, RULE + anchor, 1)
        bak = P + ".bak-gaprule2-" + time.strftime("%Y%m%d-%H%M%S")
        shutil.copy2(P, bak)
        open(P, "w", encoding="utf-8").write(src)
        print(f"[OK] 规则已插入，备份 {os.path.basename(bak)}")
        print(f"     新大小 {os.path.getsize(P)} 字节")
    else:
        print("[!] 所有锚点都没匹配到")


if __name__ == "__main__":
    main()
