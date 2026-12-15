# -*- coding: utf-8 -*-
"""最后两层优化：
  1. 说话人英文名 -> 中文名（Zagreus -> 扎格列欧斯）
  2. recipe 条件里的对话 Event ID 后面追加「NPC 原话摘要」
     例：· 「AchillesRevealsGuanYuAspect01」（阿喀琉斯：小伙子，你可能也知道…）
"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")
DLG = os.path.join(KB, "index", "dialogs.json")

# 说话人中英对照（两作主要角色）
SPEAKER_CN = {
    "Zagreus": "扎格列欧斯", "Melinoe": "墨利诺厄", "Hades": "哈迪斯",
    "Nyx": "倪克斯", "Zeus": "宙斯", "Poseidon": "波塞冬", "Athena": "雅典娜",
    "Ares": "阿瑞斯", "Aphrodite": "阿佛洛狄忒", "Artemis": "阿尔忒弥斯",
    "Dionysus": "狄俄尼索斯", "Hermes": "赫尔墨斯", "Demeter": "得墨忒尔",
    "Achilles": "阿喀琉斯", "Thanatos": "塔纳托斯", "Megaera": "墨盖拉",
    "Dusa": "杜莎", "Orpheus": "俄耳甫斯", "Eurydice": "欧律狄刻",
    "Sisyphus": "西西弗斯", "Patroclus": "帕特洛克罗斯", "Chaos": "卡俄斯",
    "Persephone": "珀耳塞福涅", "Minotaur": "弥诺陶洛斯", "Theseus": "忒修斯",
    "PoseidonMisc": "波塞冬", "Hecate": "赫卡忒", "Chronos": "克罗诺斯",
    "Selene": "塞勒涅", "Hera": "赫拉", "Apollo": "阿波罗",
    "Hephaestus": "赫菲斯托斯", "Hestia": "赫斯提亚", "Moros": "摩罗斯",
    "Nemesis": "涅墨西斯", "Icarus": "伊卡洛斯", "Odysseus": "奥德修斯",
    "Arachne": "阿拉克涅", "Narcissus": "纳西索斯", "Echo": "艾科",
    "Skelly": "斯凯利", "Charon": "卡戎", "Cerberus": "刻耳柏洛斯",
    "Hypnos": "修普诺斯", "Dora": "多拉", "HecateBoss": "赫卡忒",
    "Storyteller": "叙述者", "Narrator": "叙述者",
}

# 匹配条件行里的对话 ID
DIALOG_REF = re.compile(r'「([A-Za-z][A-Za-z0-9_]{4,})」')


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    dlg = json.loads(open(DLG, encoding="utf-8").read())

    # 1) 说话人翻译（在 description 里）
    desc_fixed = 0
    for g in lib:
        for rid, r in lib[g].items():
            d = r.get("description")
            if not isinstance(d, str) or not d:
                continue
            nd = d
            for en, cn in SPEAKER_CN.items():
                # 只替换行首的「英文名：」形式
                nd = re.sub(r'(?m)^(\s*)' + en + r'：', r'\1' + cn + '：', nd)
            if nd != d:
                r["description"] = nd
                desc_fixed += 1

    # 2) 条件里的对话 ID 追加原话摘要
    cond_fixed = 0
    for g in lib:
        for rid, r in lib[g].items():
            flat = r.get("flat")
            if not isinstance(flat, list):
                continue
            out = []
            for line in flat:
                if not isinstance(line, str):
                    out.append(line)
                    continue
                # 若这一行已经有中文摘要就不动
                if "（" in line and "：" in line:
                    out.append(line)
                    continue
                m = DIALOG_REF.search(line)
                if m:
                    ev = m.group(1)
                    items = dlg.get(ev)
                    if items:
                        first = items[0]
                        sp = SPEAKER_CN.get(first.get("speaker", ""), first.get("speaker") or "")
                        txt = first.get("text", "")[:24]
                        if sp:
                            line = line + f"（{sp}：{txt}…）"
                        else:
                            line = line + f"（{txt}…）"
                        cond_fixed += 1
                out.append(line)
            r["flat"] = out

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 说话人翻译 {desc_fixed} 处")
    print(f"[OK] 条件补原话摘要 {cond_fixed} 处")


if __name__ == "__main__":
    main()
