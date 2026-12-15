# -*- coding: utf-8 -*-
"""验证 CHALLENGE 词表改动的双向正确性：
1) 误报必须被排除（不错了 / 别的游戏）
2) 真质疑必须仍能命中（弄混 / 说错了 / 不对…）
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

FAIL = []
def chk(cond, msg):
    print(("  [OK] " if cond else "  [FAIL] ") + msg)
    if not cond:
        FAIL.append(msg)

def would_hit(line):
    if "消息已入未读" not in line:
        return False
    if not any(w in line for w in S.CHALLENGE):
        return False
    if any(w in line for w in S.CHALLENGE_NEG):
        return False
    return True

print("=" * 78)
print("一、误报必须被排除（期望 False）")
print("=" * 78)
NEG = [
    "[23:22:52] group:958971920 [reserved2] 消息已入未读：影之刃0能跟仁王一行就不错了",
    "[23:21:59] group:958971920 [reserved2] 消息已入未读：我感觉仁王3很屎",
    "[22:44:43] group:433850751 [reserved2] 消息已入未读：@你 你是不是欠我几瓶酒[表情269]",
    "[23:36:32] group:958971920 [reserved2] 消息已入未读：不赖",
    "[23:30:00] group:958971920 [reserved2] 消息已入未读：这游戏挺不错的",
    "[23:30:00] group:958971920 [reserved2] 消息已入未读：黑神话做得不错",
]
for l in NEG:
    h = would_hit(l)
    chk(not h, "不命中 | %s" % l.split("未读：")[-1][:40])

print()
print("=" * 78)
print("二、真质疑必须仍命中（期望 True）")
print("=" * 78)
POS = [
    "[19:35:14] group:433850751 [reserved2] 消息已入未读：数据库里貌似把盾3，盾2弄混了",
    "[20:00:00] group:433850751 [reserved2] 消息已入未读：你刚才说错了，盾2是卡俄斯",
    "[20:01:00] group:433850751 [reserved2] 消息已入未读：这个答案不对",
    "[20:02:00] group:433850751 [reserved2] 消息已入未读：你是不是搞错了",
    "[20:03:00] group:433850751 [reserved2] 消息已入未读：你答错了，重塑应该是 8 秒",
    "[20:04:00] group:433850751 [reserved2] 消息已入未读：又翻了半天还是没找到",
    "[20:05:00] group:433850751 [reserved2] 消息已入未读：你搞反了，盾3才是宙斯",
]
for l in POS:
    h = would_hit(l)
    chk(h, "命中   | %s" % l.split("未读：")[-1][:40])

print()
print("=" * 78)
print("三、checklist：CHALLENGE 里已无裸「错了」")
print("=" * 78)
chk("错了" not in S.CHALLENGE, "CHALLENGE 不含裸「错了」")
chk("不错" in S.CHALLENGE_NEG, "CHALLENGE_NEG 含「不错」")
chk(len(S.CHALLENGE) >= 12, "CHALLENGE 仍保留 %d 个词" % len(S.CHALLENGE))
print("  当前 CHALLENGE:", S.CHALLENGE)
print("  当前 CHALLENGE_NEG:", S.CHALLENGE_NEG)

print()
print("=" * 78)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for f in FAIL:
    print("  -", f)
print("=" * 78)
sys.exit(0 if not FAIL else 1)
