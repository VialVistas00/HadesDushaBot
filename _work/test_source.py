import io
import sys

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import hades_kb_mcp as m

print("=" * 60)
print("测试 1：block 模式 —— 提取 AphroditeSecondaryTrait 完整块")
print("=" * 60)
print(m.tool_source({"mode": "block", "query": "AphroditeSecondaryTrait", "game": "hades1"})[:2500])

print()
print("=" * 60)
print("测试 2：extract 模式 —— 抽稀有度倍率")
print("=" * 60)
for path in ("RarityLevels", "RarityLevels.Rare"):
    print(m.tool_source({
        "mode": "extract",
        "query": "AphroditeSecondaryTrait::" + path,
        "game": "hades1",
    }))
    print()

print("=" * 60)
print("测试 3：block 模式 —— 提取父表 ShopTier1Trait")
print("=" * 60)
print(m.tool_source({"mode": "block", "query": "ShopTier1Trait", "game": "hades1"})[:1200])

print()
print("=" * 60)
print("测试 4：find 模式 —— 搜 ValidWeaponMultiplier")
print("=" * 60)
print(m.tool_source({"mode": "find", "query": "ValidWeaponMultiplier", "game": "hades1", "limit": 3})[:1200])
