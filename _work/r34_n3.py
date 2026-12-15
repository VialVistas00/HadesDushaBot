import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"D:\hades-kb\raw\hades1\Scripts"
for kw in ("Nectar", "GiftDrop", "GiftData"):
    print("#" * 60); print("###", kw)
    n = 0
    for fn in sorted(os.listdir(S)):
        if not fn.endswith(".lua"): continue
        t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
        if kw not in t: continue
        for i, line in enumerate(t.split("\n"), 1):
            if kw in line:
                print(f"  {fn}:{i}  {line.strip()[:140]}")
                n += 1
                if n >= 14: break
        if n >= 14: break

print()
print("=== zh-CN 里「蜜酒」===")
Z = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"
for fn in sorted(os.listdir(Z)):
    if not fn.endswith(".sjson"): continue
    t = open(os.path.join(Z, fn), encoding="utf-8", errors="replace").read()
    for m in list(re.finditer(r"Id = \"([\w]+)\"\s*\n\s*DisplayName = \"蜜酒\"", t))[:2]:
        print(" ", fn, m.group(1))
    if "蜜酒" in t:
        idx = t.find("蜜酒")
        ln = t[:idx].count("\n") + 1
        print(f"  {fn}:{ln}  ...{t[max(0,idx-120):idx+120]}...".replace("\n", " "))
        break
