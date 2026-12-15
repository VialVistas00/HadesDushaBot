import io
import sys
import re
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
TXT1 = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"

print("=== TemporaryBoonRarityTrait 在哪些脚本 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "TemporaryBoonRarityTrait" in c:
        print("  %s: %d 处" % (fn, c.count("TemporaryBoonRarityTrait")))

print()
print("=== TraitData 定义 ===")
for fn in ("TraitData.lua", "TraitData_Keepsake.lua", "TraitLogic.lua"):
    p = os.path.join(SD1, fn)
    if not os.path.isfile(p):
        continue
    c = open(p, encoding="utf-8", errors="ignore").read()
    m = re.search(r"^\tTemporaryBoonRarityTrait\s*=\s*$", c, re.M)
    if m:
        s = c[: m.start()].count("\n")
        lines = c.split("\n")
        print("  [%s] 定义在 L%d" % (fn, s + 1))
        for j in range(s, min(s + 32, len(lines))):
            print("    %d: %s" % (j + 1, lines[j].rstrip()[:130]))
        print()

print("=== 中文文本里的纱线描述 ===")
for fn in os.listdir(TXT1):
    if not fn.endswith(".sjson"):
        continue
    p = os.path.join(TXT1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    for kw in ("TemporaryBoonRarityTrait", "YarnOfAriadne", "Ariadne"):
        if kw in c:
            idx = c.find(kw)
            print("  [%s] 命中 %s @%d" % (fn, kw, idx))
            print("  " + c[max(0, idx - 150) : idx + 500].replace("\n", "\n  ")[:900])
            print()
            break
