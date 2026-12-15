# -*- coding: utf-8 -*-
"""验证本轮路由修复：
1) tool_entry 现在能返回「盾2/盾3」编号（原来只返回游戏文本原文，bot 因此说"库里没写死"）
2) hades_recipe 的 description 已改为「首选工具」
3) scan_gaps 现在能抓到「盾3盾2写反了」
"""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import hades_kb_mcp as M
import scan_gaps as S

FAIL = []
def chk(cond, msg):
    print(("  [OK] " if cond else "  [FAIL] ") + msg)
    if not cond:
        FAIL.append(msg)

print("=" * 80)
print("一、tool_entry 现在返回编号（这是本轮核心）")
print("=" * 80)
CASES = [
    ("ShieldRushBonusProjectileTrait", ["盾2", "卡俄斯"]),
    ("ShieldTwoShieldTrait", ["盾3", "宙斯"]),
    ("ShieldLoadAmmoTrait", ["盾4", "贝奥武夫"]),
    ("SpearSpinTravel", ["矛4", "关羽"]),
    ("SwordCriticalParryTrait", ["剑2", "涅墨西斯"]),
]
for tid, must in CASES:
    out = M.tool_entry({"id": tid, "game": "hades1"}) or ""
    miss = [x for x in must if x not in out]
    ok = not miss and "401" not in out and "Unauthorized" not in out
    chk(ok, "%-34s 长度=%-5d %s" % (tid, len(out), "" if ok else "缺/错:%s" % miss))
    if tid == "ShieldRushBonusProjectileTrait":
        print("  " + "-" * 74)
        for ln in out.split("\n")[:8]:
            print("  | " + ln)
        print("  " + "-" * 74)

print()
print("=" * 80)
print("二、tool_entry 对没有 recipe 条目的 id 仍能退回原文（不破坏原功能）")
print("=" * 80)
out = M.tool_entry({"id": "Dusa_0009", "game": "hades1"}) or ""
print("  Dusa_0009 -> 长度=%d" % len(out))
print("  前 120 字:", out[:120].replace("\n", " "))
chk(len(out) > 10, "Dusa_0009 仍有返回")

print()
print("=" * 80)
print("三、hades_recipe description 已改")
print("=" * 80)
desc = M.TOOLS["hades_recipe"]["schema"]["description"]
chk("首选工具" in desc, "含「首选工具」")
chk("数值" in desc and "编号" in desc, "含「数值」「编号」关键词")
chk("怎么解锁】专用工具" not in desc, "已去掉「怎么解锁专用工具」的旧定位")
print("  新描述前 180 字:")
print("  " + desc[:180].replace("\n", " "))

print()
print("=" * 80)
print("四、scan_gaps 现在能抓「盾3盾2写反了」")
print("=" * 80)
LINE = "[00:58:38] group:433850751 [reserved2] 消息已入未读：@你 盾3盾2写反了"
hit = ("消息已入未读" in LINE
       and any(w in LINE for w in S.CHALLENGE)
       and not any(w in LINE for w in S.CHALLENGE_NEG))
chk(hit, "「盾3盾2写反了」被识别为质疑")
print("  命中词:", [w for w in S.CHALLENGE if w in LINE])

print()
print("=" * 80)
print("五、反向：玩笑话仍被排除")
print("=" * 80)
for l in ["[00:53:04] 消息已入未读：好严谨的ai",
          "[23:22:52] 消息已入未读：影之刃0能跟仁王一行就不错了"]:
    h = ("消息已入未读" in l
         and any(w in l for w in S.CHALLENGE)
         and not any(w in l for w in S.CHALLENGE_NEG))
    chk(not h, "不命中 | %s" % l.split("未读：")[-1][:30])

print()
print("=" * 80)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for f in FAIL:
    print("  -", f)
print("=" * 80)
sys.exit(0 if not FAIL else 1)
