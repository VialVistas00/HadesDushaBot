# -*- coding: utf-8 -*-
"""把关羽形态条目升级成「带 NPC 原话 + 触发方式」的完整回答。

补充的关键信息（来自 NPCData.lua:7510-7546）：
  Priority = true                          → 最高优先级，会插队
  StatusAnimation = StatusIconWantsToTalkImportant → 头顶出现「有话要说」图标
  UseableOffSource = true                  → 不用靠近也能触发
  OnQueuedFunctionName = CheckDistanceTriggerThread → 靠近时自动触发
"""
import json
import os

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

ANSWER = """【关羽形态（矛4）· 永恒之矛】

**谁告诉你的**：阿喀琉斯会主动找你，头顶出现「有话要说」的重要图标，
这时候他会跟你说他看到的幻象——

> 阿喀琉斯：「小伙子，你可能也知道，我和你使用的武器还有点关系，
> 曾经一度也有一把。当然，我当时不知道它的厉害，好像有点离题了。
> 它有时候……还保持着和我的关系。我就看到过一些幻象。」

> 扎格列欧斯：「什么，您是说永恒之矛瓦拉塔？这……异乎寻常，
> 而且有点令人担忧。那么，您看到了什么？」

> 阿喀琉斯：「是这样……我看到了一个伟大的，有胡子的战士。比我高大，
> 一头黑发。他的瓦拉塔的姿态与我所熟悉的任何姿态都有所不同。
> 然后他走了。但是，这些词仍然挥之不去：
> **我透过绯红凤凰的眼睛看着你。**」

> 阿喀琉斯：「还有，这也不是我第一次看到这些幻象。很久以前……
> 我还看到过瓦拉塔的另一位主人，那就是你。你的冥府兵器……肯定出自
> 命运女神之手，它们早就知道挥舞自己的主人是谁。
> 现在，它们要请你帮个忙。找到瓦拉塔，说出唤醒它的咒语，去吧。」

**唤醒咒语**：「我透过绯红凤凰的眼睛看着你」
（拿着瓦拉塔，对武器说出这句话，关羽形态就开了）

**要凑齐这五件事，他才会主动提**：
1. 在承包商那里买过「委托日志」
2. 打开过武器形态界面（冥府大厅的武器架）
3. 已解锁的武器形态总数 ≥ 5 个（任何武器都算）
4. 已经去过冥府大厅（打赢哈迪斯回大厅后计入）
5. 之前听过阿喀琉斯几条闲聊中的任意一条
   （AchillesMiscMeeting02 / 04 / 04_B / AboutWeaponEnchantments01 /
     AboutChironAspect01 / AboutAchillesAspect01）

**另外还有两个限制**：
- 当时不能正在看 PersephoneMeeting08 / PersephoneMeeting09 那两段剧情
- 不能处于回忆场景（InFlashback）

**为什么他会主动找你**
这段对话在源码里标了 `Priority = true`（最高优先级，会插队其他对话）
和 `StatusAnimation = StatusIconWantsToTalkImportant`（头顶显示重要对话图标）。
所以不是你去问他，而是他来找你 —— 靠近就会触发。

**出处**：WeaponUpgradeData.lua:88-93（解锁条件）
        NPCData.lua:7510-7546（对话内容与触发方式）"""


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())

    # 找到 slang_spear4（矛4 的人工条目），升级它的 answer
    target = None
    for g in lib:
        if "slang_spear4" in lib[g]:
            target = lib[g]["slang_spear4"]
            break

    if target:
        target["answer"] = ANSWER
        target["description"] = "阿喀琉斯主动告诉你的幻象，唤醒咒语是「我透过绯红凤凰的眼睛看着你」"
        print("[OK] 已更新 slang_spear4")

    # 同时给 SpearSpinTravel（正式条目）补 description
    for g in lib:
        if "SpearSpinTravel" in lib[g]:
            r = lib[g]["SpearSpinTravel"]
            r["description"] = (
                "揭示者：阿喀琉斯（他会主动找你，头顶有「有话要说」图标）\n"
                "唤醒咒语：「我透过绯红凤凰的眼睛看着你」\n"
                "\n"
                "阿喀琉斯原话：\n"
                "  「小伙子，你可能也知道，我和你使用的武器还有点关系，曾经一度也有一把。\n"
                "   当然，我当时不知道它的厉害，好像有点离题了。它有时候……还保持着和我的关系。\n"
                "   我就看到过一些幻象。」\n"
                "  「我看到了一个伟大的，有胡子的战士。比我高大，一头黑发。\n"
                "   他的瓦拉塔的姿态与我所熟悉的任何姿态都有所不同。然后他走了。\n"
                "   但是，这些词仍然挥之不去：我透过绯红凤凰的眼睛看着你。」\n"
                "  「找到瓦拉塔，说出唤醒它的咒语，去吧。」"
            )
            print("[OK] 已更新 SpearSpinTravel 的 description")

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"  hades1: {len(lib.get('hades1', {}))} 条")


if __name__ == "__main__":
    main()
