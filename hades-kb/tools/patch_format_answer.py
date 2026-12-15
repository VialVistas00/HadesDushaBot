# -*- coding: utf-8 -*-
"""让 format_recipe 支持人工条目的 answer 字段（社区常识类）。"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "recipe_lookup.py")
src = open(P, encoding="utf-8").read()

old = '''def format_recipe(r, verbose=True):
    if not r:
        return None
    head = f"【{r['title']}】"
    extra = []
    if r.get("weapon"):
        extra.append(r["weapon"])
    extra.append(r.get("kind", ""))
    extra.append((r.get("game") or "").upper())
    head += "  ·  ".join([""] + [e for e in extra if e]) if extra else ""

    lines = [head]
    if r.get("description"):
        lines.append(r["description"])
    lines.append("")
    if r.get("flat"):
        lines.append("【解锁条件】")
        lines.extend(r["flat"])
    else:
        lines.append("（这条没有记录到具体条件）")
    if verbose and r.get("sources"):
        lines.append("")
        lines.append("【出处】")
        for s in r["sources"][:4]:
            lines.append("  · " + s)
    return "\\n".join(lines)
'''

new = '''def format_recipe(r, verbose=True):
    if not r:
        return None
    head = f"【{r['title']}】"
    extra = []
    if r.get("weapon"):
        extra.append(r["weapon"])
    extra.append(r.get("kind", ""))
    extra.append((r.get("game") or "").upper())
    head += "  ·  ".join([""] + [e for e in extra if e]) if extra else ""

    lines = [head]
    if r.get("description"):
        lines.append(r["description"])

    # 人工条目（社区常识）：直接给完整答案，不再走「解锁条件」那套格式
    answer = r.get("answer")
    if answer:
        lines.append("")
        lines.extend(answer.split("\\n"))
        if verbose and r.get("source"):
            lines.append("")
            lines.append("【依据】" + r["source"])
        return "\\n".join(lines)

    lines.append("")
    if r.get("flat"):
        lines.append("【解锁条件】")
        flat = r["flat"]
        # flat 可能是 list（已展开的行）或 bool（旧格式标记）
        if isinstance(flat, (list, tuple)):
            lines.extend(flat)
        else:
            lines.append("（条件链见下方出处对应文件）")
    else:
        lines.append("（这条没有记录到具体条件）")

    if verbose and r.get("sources"):
        lines.append("")
        lines.append("【出处】")
        for s in r["sources"][:4]:
            lines.append("  · " + s)
    return "\\n".join(lines)
'''

if old in src:
    src = src.replace(old, new, 1)
    bak = P + ".bak-fmt-" + time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(P, bak)
    open(P, "w", encoding="utf-8").write(src)
    print("[OK] format_recipe 已支持 answer 字段")
else:
    print("[!] 未匹配到原函数，未修改")
