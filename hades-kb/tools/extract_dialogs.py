# -*- coding: utf-8 -*-
"""修正版对话提取器：用更宽松的方式匹配，且优先按 Event 分组。

之前漏掉 AchillesRevealsGuanYuAspect01 的原因：
  正则 `Id = "..." Speaker = "..." [^{}]*? DisplayName = "..."` 里
  `[^{}]` 遇到块内出现 `{`（如 {#DialogueItalicFormat}）就断了。

新做法：
  1. 先按 `Event: Xxx` 把全文切成段（每个 Event 块从注释开始）
  2. 每块内找所有 `Id / Speaker / DisplayName` 三元组
"""
import json
import os
import re
from collections import defaultdict

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
TXT2 = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")
OUT = os.path.join(KB, "index", "dialogs.json")

FMT = re.compile(r'\{[^}]*\}')


def clean(s: str) -> str:
    s = FMT.sub("", s)
    s = s.replace("\\n", " ").replace("\n", " ")
    return re.sub(r'\s+', ' ', s).strip()


# 一条条目：Id / Speaker(可选) / DisplayName
ENTRY = re.compile(
    r'Id\s*=\s*"([^"]+)"'
    r'(?:\s*Speaker\s*=\s*"([^"]*)")?'
    r'(?:\s*[A-Za-z]+\s*=\s*"[^"]*")*?'
    r'\s*DisplayName\s*=\s*"((?:[^"\\]|\\.)*)"',
    re.S,
)

EVENT_MARK = re.compile(r'Event:\s*([A-Za-z0-9_]+)')


def parse_file(path, game, out):
    c = open(path, encoding="utf-8", errors="ignore").read()
    count = 0

    # 找到所有 Event 标记的位置
    marks = [(m.start(), m.group(1)) for m in EVENT_MARK.finditer(c)]
    if not marks:
        return 0

    # 每个 Event 的作用域：从它的标记位置，到下一个 Event 标记
    for idx, (pos, ev) in enumerate(marks):
        end = marks[idx + 1][0] if idx + 1 < len(marks) else len(c)
        seg = c[pos:end]

        # 在这一段里找所有条目
        for m in ENTRY.finditer(seg):
            did, speaker, text = m.group(1), m.group(2) or "", m.group(3)
            if not re.search(r'[\u4e00-\u9fff]', text):
                continue
            t = clean(text)
            if len(t) < 4:
                continue
            out[ev].append({
                "game": game,
                "speaker": speaker,
                "text": t,
                "id": did,
            })
            count += 1
    return count


def main():
    dialogs = defaultdict(list)
    total = 0

    for d, game in ((TXT1, "hades1"), (TXT2, "hades2")):
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".sjson"):
                continue
            p = os.path.join(d, fn)
            n = parse_file(p, game, dialogs)
            if n:
                print(f"  {game}/{fn}: {n} 条")
            total += n

    result = {}
    for ev, items in dialogs.items():
        seen = set()
        uniq = []
        for it in items:
            k = (it["speaker"], it["text"])
            if k in seen:
                continue
            seen.add(k)
            uniq.append(it)
        result[ev] = uniq

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)

    print(f"[OK] {OUT}")
    print(f"  Event 数: {len(result)}")
    print(f"  台词总数: {total}")

    # 自检：六个形态揭示对话
    print("\n=== 自检：形态揭示对话 ===")
    for ev in ("NyxRevealsArthurAspect01", "AchillesRevealsGuanYuAspect01",
               "ZeusRevealsLuciferAspect01", "ArtemisRevealsRamaAspect01",
               "ChaosRevealsBeowulfAspect01", "MinotaurRevealsGilgameshAspect01"):
        n = len(result.get(ev, []))
        print(f"  {ev}: {n} 条")


if __name__ == "__main__":
    main()
