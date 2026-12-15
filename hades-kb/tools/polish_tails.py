# -*- coding: utf-8 -*-
"""处理「必须没看过」类条件里的裸 ID（格式是 `· AchillesMiscMeeting04`，没加引号）。"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")
DLG = os.path.join(KB, "index", "dialogs.json")

SPEAKER_CN = {
    "Zagreus": "扎格列欧斯", "Melinoe": "墨利诺厄", "Hades": "哈迪斯",
    "Nyx": "倪克斯", "Zeus": "宙斯", "Poseidon": "波塞冬", "Athena": "雅典娜",
    "Ares": "阿瑞斯", "Aphrodite": "阿佛洛狄忒", "Artemis": "阿尔忒弥斯",
    "Dionysus": "狄俄尼索斯", "Hermes": "赫尔墨斯", "Demeter": "得墨忒尔",
    "Achilles": "阿喀琉斯", "Thanatos": "塔纳托斯", "Megaera": "墨盖拉",
    "Dusa": "杜莎", "Orpheus": "俄耳甫斯", "Eurydice": "欧律狄刻",
    "Sisyphus": "西西弗斯", "Patroclus": "帕特洛克罗斯", "Chaos": "卡俄斯",
    "Persephone": "珀尔塞福涅", "Minotaur": "弥诺陶洛斯", "Theseus": "忒修斯",
    "Hecate": "赫卡忒", "Chronos": "克罗诺斯", "Selene": "塞勒涅",
    "Hera": "赫拉", "Apollo": "阿波罗", "Hephaestus": "赫菲斯托斯",
    "Hestia": "赫斯提亚", "Moros": "摩罗斯", "Nemesis": "涅墨西斯",
    "Icarus": "伊卡洛斯", "Odysseus": "奥德修斯", "Arachne": "阿拉克涅",
    "Skelly": "斯凯利", "Charon": "卡戎", "Hypnos": "修普诺斯", "Dora": "多拉",
}

WEAPON_FIX = {
    "月石之弓": "索心弓", "冥河之剑": "冥界之刃", "埃癸斯之盾": "混沌之盾",
    "马尔丰之拳": "双子之拳", "伊格尼斯炮": "狮鹫坚炮", "月杖": "月石法杖",
}

# 行尾的裸 ID（` · XxxYyy` 形式）
TAIL_ID = re.compile(r'^(\s*·\s*)([A-Za-z][A-Za-z0-9_]{4,})\s*$')


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    dlg = json.loads(open(DLG, encoding="utf-8").read())

    n_id = 0
    n_wpn = 0

    for g in lib:
        for rid, r in lib[g].items():
            # 1) steps 里的武器旧名（steps 是嵌套结构，转成 JSON 字符串处理）
            steps = r.get("steps")
            if isinstance(steps, (list, dict)):
                s = json.dumps(steps, ensure_ascii=False)
                for old, new in WEAPON_FIX.items():
                    if old in s:
                        s = s.replace(old, new)
                        n_wpn += 1
                try:
                    r["steps"] = json.loads(s)
                except Exception:
                    pass

            # 2) flat 里行尾裸 ID
            flat = r.get("flat")
            if not isinstance(flat, list):
                continue
            out = []
            for line in flat:
                if isinstance(line, str):
                    m = TAIL_ID.match(line)
                    if m:
                        ind, ev = m.group(1), m.group(2)
                        items = dlg.get(ev)
                        if items:
                            first = items[0]
                            sp = SPEAKER_CN.get(first.get("speaker", ""), "")
                            txt = first.get("text", "")[:20]
                            line = line + (f"（{sp}：{txt}…）" if sp else f"（{txt}…）")
                        else:
                            line = line + "（该对话暂无中文译文）"
                        n_id += 1
                out.append(line)
            r["flat"] = out

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] steps 武器名修正 {n_wpn} 处")
    print(f"[OK] 行尾裸 ID 补注 {n_id} 处")


if __name__ == "__main__":
    main()
