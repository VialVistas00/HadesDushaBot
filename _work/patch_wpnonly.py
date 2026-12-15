# -*- coding: utf-8 -*-
"""lookup：只说了武器名、没说第几形态时，返回形态对照总表。
原逻辑 len(cands)==1 才返回，而 weapon 字段恒为 None，所以永远返回 None。
"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\tools\recipe_lookup.py"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

old = '''    if weapon and not num:
        cands = [r for r in items if r.get("weapon") == weapon and r.get("flat")]
        if len(cands) == 1:
            return cands[0]'''

new = '''    if weapon and not num:
        cands = [r for r in items if r.get("weapon") == weapon and r.get("flat")]
        if len(cands) == 1:
            return cands[0]
        # 只报了武器名、没报第几形态：给形态对照总表，让用户看到该武器全部 4 个形态
        for r in items:
            if r.get("id") == "aspect_map_all":
                return r'''

src = open(P, encoding="utf-8").read()
n = src.count(old)
print("匹配次数:", n)
if n != 1:
    print("[FAIL] 未唯一匹配，未写入")
    sys.exit(1)

src = src.replace(old, new)
try:
    compile(src, P, "exec")
    print("[OK] 语法检查通过")
except SyntaxError as e:
    print("[FAIL]", e)
    sys.exit(1)

bak = P + ".bak-wpnonly-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("[OK] 写回 | 备份", os.path.basename(bak))
