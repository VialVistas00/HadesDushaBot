import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"D:\hades-kb\raw\hades1\Scripts"

def show(fn, a, b):
    lines = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read().split("\n")
    print("=" * 66); print(f"{fn} [{a}-{b}]")
    for i in range(a - 1, min(len(lines), b)):
        print(f"{i+1:5d}| {lines[i][:150]}")

show("CodexData.lua", 1675, 1700)
show("LootData.lua", 1, 1)

print()
print("### LootData 里 GiftDrop / SuperGiftDrop 的定义位置")
t = open(os.path.join(S, "LootData.lua"), encoding="utf-8", errors="replace").read()
for m in re.finditer(r"^\s*(GiftDrop|SuperGiftDrop|GiftDropRunProgress)\s*=", t, re.M):
    ln = t[:m.start()].count("\n") + 1
    print(f"  {ln}: {t.split(chr(10))[ln-1].strip()[:120]}")

print()
print("### RoomData/ConditionalItemData 里 GiftDrop 出现的前 8 行")
n = 0
for fn in ("ConditionalItemData.lua", "RoomData.lua", "EncounterData.lua"):
    tt = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
    for i, line in enumerate(tt.split("\n"), 1):
        if "GiftDrop" in line or "GiftPoints" in line:
            print(f"  {fn}:{i}  {line.strip()[:130]}")
            n += 1
            if n >= 8: break
    if n >= 8: break
