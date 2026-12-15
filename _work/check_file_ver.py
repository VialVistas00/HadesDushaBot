import io
import sys
import os
import hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "LootData.lua")
raw = open(p, "rb").read()
print("=== 文件信息 ===")
print("  路径:", p)
print("  大小: %.1f KB" % (len(raw) / 1024))
print("  MD5 :", hashlib.md5(raw).hexdigest())
print("  行数:", raw.decode("utf-8", "ignore").count("\n") + 1)

# 看文件头尾
txt = raw.decode("utf-8", "ignore")
lines = txt.split("\n")
print()
print("=== 前 12 行 ===")
for i in range(min(12, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:130]))
print()
print("=== 后 6 行 ===")
for i in range(max(0, len(lines) - 6), len(lines)):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:130]))

# 关键结构检查
print()
print("=== 结构性检查 ===")
for kw in ("RandomLoot", "LootData =", "WeaponUpgrade", "TemporaryBoonRarityTrait",
           "BuffFutureRarity", "Eurydice"):
    print("  %-28s 出现 %d 次" % (kw, txt.count(kw)))
