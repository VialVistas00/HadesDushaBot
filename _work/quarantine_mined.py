# -*- coding: utf-8 -*-
"""隔离自动挖掘的未复核数据（mined.json）。

问题：mined_* 条目的内容是对「关键词附近字段」的机械摘录，与问题无关。
  例：问「杖1特攻打特效还是物理」→ 给 WeaponStaffSwing Value=400 / Duration=0.1
  还带「（自动挖掘，待人工复核）」字样、source 为 None。
而且它的 title 就是用户原话，会在别名阶段抢先命中，把人工做对的条目挤掉。

处置：移到 data/_unverified/ 子目录（不删，静置待人工复核），
     merge_faq 只扫 data/*.json，子目录不会参与合并。
"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
D = r"D:\hades-kb\data"
SUB = os.path.join(D, "_unverified")
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

TARGETS = ["mined.json"]
os.makedirs(SUB, exist_ok=True)
print("隔离目录:", SUB)

for f in TARGETS:
    src = os.path.join(D, f)
    if not os.path.isfile(src):
        print("  %s 不存在，跳过" % f)
        continue
    # 先看看里面有几条
    try:
        d = json.loads(open(src, encoding="utf-8").read())
        n = len(d.get("entries", []))
    except Exception:
        n = -1
    dst = os.path.join(SUB, f)
    if os.path.exists(dst):
        dst = os.path.join(SUB, f + ".bak-" + TS)
    shutil.move(src, dst)
    print("  已移动 %s（%d 条）-> _unverified/%s" % (f, n, os.path.basename(dst)))

print()
print("=== data/ 顶层还剩的 json（会参与 merge 的）===")
for f in sorted(os.listdir(D)):
    fp = os.path.join(D, f)
    if os.path.isfile(fp) and f.endswith(".json"):
        print("  ", f)
print()
print("=== _unverified/ 里的（不参与 merge）===")
for f in sorted(os.listdir(SUB)):
    print("  ", f)
