import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"D:\hades-kb\raw\hades1\Scripts"
targets = ('"GiftDrop"', '"SuperGiftDrop"', "GiftDrop =", "GiftPoints")
n = 0
for fn in sorted(os.listdir(S)):
    if not fn.endswith(".lua"): continue
    t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
    for i, line in enumerate(t.split("\n"), 1):
        if any(x in line for x in targets) and "VoiceLines" not in line:
            print(f"  {fn}:{i}  {line.strip()[:140]}")
            n += 1
            if n >= 30: break
    if n >= 30: break
print("命中", n)
