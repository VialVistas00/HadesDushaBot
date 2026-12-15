# -*- coding: utf-8 -*-
"""给六个形态配方补充「揭示对话」字段，并把对话 ID 换成 NPC 原话摘要。

问题：hades_recipe 返回的条件里只有 `NyxRevealsArthurAspect01` 这种 ID，
玩家看不懂。现在把每个形态的揭示台词摘要写进 description。

从 dialogs.json 里取，不编造。
"""
import json
import os

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")
DLG = os.path.join(KB, "index", "dialogs.json")

# 形态 -> 揭示对话 Event（已核实：Gilgamesh 是 Minotaur 不是 Hades）
ASPECT_EVENT = {
    "SwordConsecrationTrait": "NyxRevealsArthurAspect01",
    "SpearSpinTravel": "AchillesRevealsGuanYuAspect01",
    "GunLoadedGrenadeTrait": "ZeusRevealsLuciferAspect01",
    "BowBondTrait": "ArtemisRevealsRamaAspect01",
    "ShieldLoadAmmoTrait": "ChaosRevealsBeowulfAspect01",
    "FistDetonateTrait": "MinotaurRevealsGilgameshAspect01",
}

# 六个形态各自的「唤醒咒语」（从台词里提取的关键句）
INCANTATION = {
    "SwordConsecrationTrait": "汝在石之监狱得到赦免",
    "SpearSpinTravel": "我透过绯红凤凰的眼睛看着你",
    "GunLoadedGrenadeTrait": "我看到高傲的你从天堂跌落下来，落入了地狱的烈焰之中",
    "BowBondTrait": "我看到第七化身的手将你拉开",
    "ShieldLoadAmmoTrait": "我看到你傲然屹立在巨蛇的烈焰之中",
    "FistDetonateTrait": "我见到你征服了荒野，与死亡谈笑风生",
}


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    dlg = json.loads(open(DLG, encoding="utf-8").read())

    fixed = 0
    for g in lib:
        for rid, r in lib[g].items():
            ev = ASPECT_EVENT.get(rid)
            if not ev:
                continue
            items = dlg.get(ev) or []
            if not items:
                print(f"[!] {rid}: 对话库里没有 {ev}")
                continue

            # 取说话人名字（第一个 Speaker）
            speaker = ""
            for it in items:
                if it.get("speaker"):
                    speaker = it["speaker"]
                    break
            cn_names = {
                "Nyx": "倪克斯", "Achilles": "阿喀琉斯", "Zeus": "宙斯",
                "Artemis": "阿尔忒弥斯", "Chaos": "卡俄斯", "Minotaur": "弥诺陶洛斯",
                "Hades": "哈迪斯",
            }
            sp_cn = cn_names.get(speaker, speaker)

            inc = INCANTATION.get(rid, "")
            lines = [
                f"揭示者：{sp_cn}",
                f"唤醒咒语：「{inc}」",
                "",
                "原话摘录：",
            ]
            for it in items[:3]:
                sp = cn_names.get(it.get("speaker", ""), it.get("speaker") or "旁白")
                lines.append(f"  {sp}：{it.get('text','')}")

            r["description"] = "\n".join(lines)
            # 原 Event 名保留在 aliases，方便检索
            al = r.get("aliases") or []
            if ev not in al:
                al.append(ev)
            r["aliases"] = al
            # 该形态的揭示对话也算别名
            for kw in (sp_cn, inc[:6]):
                if kw and kw not in al:
                    al.append(kw)
            fixed += 1

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 补充 {fixed} 个形态的揭示对话")
    for g in ("hades1", "hades2"):
        print(f"  {g}: {len(lib.get(g, {}))} 条")


if __name__ == "__main__":
    main()
