# -*- coding: utf-8 -*-
"""给 merge_faq.py 加清理规则：删除 id 以 mined_ 开头的自动挖掘条目。
它们 kind="深挖结论" 不在 MANAGED_KINDS 里，原来的清理逻辑碰不到。
"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\tools\merge_faq.py"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

src = open(P, encoding="utf-8").read()
old = '''    # 清掉上一次合并的条目
    removed = 0
    for g in list(lib.keys()):
        for rid in [k for k, v in lib[g].items() if v.get("kind") in MANAGED_KINDS]:
            del lib[g][rid]
            removed += 1'''
new = '''    # 清掉上一次合并的条目
    removed = 0
    for g in list(lib.keys()):
        for rid in [k for k, v in lib[g].items() if v.get("kind") in MANAGED_KINDS]:
            del lib[g][rid]
            removed += 1

    # 额外清理：自动挖掘的未复核条目（id 以 mined_ 开头，kind="深挖结论"）。
    # 它们的内容是「关键词附近字段」的机械摘录，会因 title 等于用户原话而抢先命中，
    # 把人工做对的条目挤掉。data/_unverified/ 里保留原件供人工复核。
    mined_removed = 0
    for g in list(lib.keys()):
        for rid in [k for k in lib[g] if str(k).startswith("mined_")]:
            del lib[g][rid]
            mined_removed += 1
    if mined_removed:
        print(f"  清掉自动挖掘条目 {mined_removed} 条（mined_*）")'''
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
bak = P + ".bak-rmmined-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("[OK] 写回 | 备份", os.path.basename(bak))

print()
print("=== 跑一次验证（应清 0 条，因为已手动删过）===")
import subprocess
p = subprocess.run([r"C:\Users\HPCT\tools\python\python.exe", P], capture_output=True)
print(p.stdout.decode("utf-8", errors="replace").strip())
if p.stderr:
    print("[stderr]", p.stderr.decode("utf-8", errors="replace")[:300])
