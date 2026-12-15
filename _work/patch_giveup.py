# -*- coding: utf-8 -*-
"""补 GIVEUP 词表：18:48 的回复「按标识符取不那段数字」没被「取不到」命中。
另把常见变体一起补上。"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\tools\scan_gaps.py"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

src = open(P, encoding="utf-8").read()
old = '''    "没有具体数字", "没有统一数字", "没有找到", "资料库没有",
]'''
new = '''    "没有具体数字", "没有统一数字", "没有找到", "资料库没有",
    # 补充：实测漏检过「按标识符取不那段数字」（"取不到"匹配不上"取不..."）
    "取不", "拿不到", "查不出", "说不准", "对不上号",
]'''
n = src.count(old)
print("匹配次数:", n)
if n != 1:
    print("[FAIL] 未唯一匹配")
    sys.exit(1)
src = src.replace(old, new)
try:
    compile(src, P, "exec")
    print("[OK] 语法检查通过")
except SyntaxError as e:
    print("[FAIL]", e)
    sys.exit(1)

bak = P + ".bak-giveup-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("[OK] 写回 | 备份", os.path.basename(bak))
print()
print("=== 验证新词表能抓到 18:48 那条 ===")
sys.path.insert(0, os.path.dirname(P))
import importlib
import scan_gaps as S
importlib.reload(S)
line = ("[18:48:20] 杖1攻击数值这事我翻了一阵，只能确认结构：杖的攻击是 WeaponStaffSwing 三段"
        "（Swing2/Swing3）+ 第五段 WeaponStaffSwing5（攻击EX）+ 冲刺攻击 WeaponStaffDash"
        "（WeaponSets.lua:191）。但每段具体伤害数值写在 WeaponData_Staff.lua 的武器定义里，"
        "我这边按标识符取不那段数字，所以给不了完整表。")
hit = [w for w in S.GIVEUP if w in line]
print("  命中词:", hit)
print("  判定:", "会报为推脱 ✅" if hit else "仍未命中 ❌")
