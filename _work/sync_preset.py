# -*- coding: utf-8 -*-
"""把新生成的 hades-qa.patch.yml 同步到 DSH 实际读取的 profile 目录。

两个 qq-agent-presets 都是普通目录（不是 junction）：
  C:\\qq-bridge\\plugins\\qq-agent-presets\\presets\\        ← 生成物
  C:\\Users\\HPCT\\.dsh\\profiles\\node_modules\\qq-agent-presets\\presets\\  ← DSH 读这里
qq-chat / qq-chat-v2 两边一致，只有 hades-qa 停在 11-25（因为它一直不在 PRESETS 里，
build 脚本不管它，也从没人手动同步过）。
"""
import sys, io, os, shutil, datetime, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

SRC = r"C:\qq-bridge\plugins\qq-agent-presets\presets\hades-qa.patch.yml"
DST = r"C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\presets\hades-qa.patch.yml"

def h(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]

print("源 :", os.path.getsize(SRC), "字节  sha=", h(SRC))
print("目标:", os.path.getsize(DST), "字节  sha=", h(DST))
print()

if h(SRC) == h(DST):
    print("[=] 已一致，无需复制")
else:
    bak = DST + ".bak-presetsync-" + TS
    shutil.copy2(DST, bak)
    print("旧版备份:", os.path.basename(bak))
    shutil.copy2(SRC, DST)
    print("[OK] 已复制")

print()
print("复制后目标:", os.path.getsize(DST), "字节  sha=", h(DST), "| 一致:", h(SRC) == h(DST))

print()
print("=" * 76)
print("目标文件里的规则校验")
print("=" * 76)
t = open(DST, encoding="utf-8", errors="ignore").read()
for kw in ["数值、倍率、形态编号", "按顺序试完这三步", "问形态编号",
           "解锁 / 数值 / 编号 / 机制", "数值、倍率、编号、敌人参数不归它"]:
    print("  %-38s %s" % (kw, "有 ✅" if kw in t else "无 ❌"))
for kw in ["「怎么解锁 / 怎么获得 / 需要什么条件」先用这个",
           "【遇到「取不到数据」时必须用 hades_source 自救】"]:
    print("  %-48s %s" % (kw[:46], "在 ❌" if kw in t else "不在 ✅"))
