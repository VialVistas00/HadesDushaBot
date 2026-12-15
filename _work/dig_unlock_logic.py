import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 搜形态解锁的判定逻辑
KEYWORDS = ["WeaponEnchantment", "UnlockWeaponAspect", "AspectUnlocked",
            "RequiredMinUnlockedWeaponEnchantments", "WeaponUpgradeScreen",
            "CanUpgradeWeapon", "GetUnlockedAspectCount"]

print("=== 形态解锁判定相关 ===")
for kw in KEYWORDS:
    hits = []
    for fn in sorted(os.listdir(SD1)):
        if not fn.endswith(".lua"):
            continue
        p = os.path.join(SD1, fn)
        c = open(p, encoding="utf-8", errors="ignore").read()
        if kw in c:
            hits.append((fn, c.count(kw)))
    if hits:
        print("\n%s:" % kw)
        for fn, n in hits[:6]:
            print("   %s (%d)" % (fn, n))

# 找 WeaponUpgradeScreen 里的解锁判定
print("\n\n=== WeaponUpgradeScreen 解锁逻辑 ===")
for fn in sorted(os.listdir(SD1)):
    if "Weapon" not in fn or not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "UpgradeChoice" in c and "Aspect" in c:
        print("  候选:", fn)
