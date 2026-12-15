# -*- coding: utf-8 -*-
"""核查 scan_gaps 的 A 类（回答推脱）检测盲区。

假设：scan_bridge_log() 只扫 bridge.out 里含「AI 内部输出 / AI 输出」的行，
      那是 bot 的内心独白；而真正发给用户的回复走 qq_send_message 工具，
      记在 state/tool-calls.jsonl —— 所以 A 类实际上从来没被有效检测过。
"""
import sys, io, os, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BRIDGE = r"C:\qq-bridge"
GIVEUP = [
    "原文里没写", "原文没写", "资料库里没", "资料库缺", "查不到", "没查到",
    "没有收录", "给不出", "取不到", "无法确认", "不确定", "不清楚",
    "没有具体数字", "没有统一数字", "没有找到", "资料库没有",
]

print("=" * 78)
print("一、bridge.out 里有多少「AI 内部输出」行？（scan_gaps 现在的扫描对象）")
print("=" * 78)
p1 = os.path.join(BRIDGE, "logs", "bridge.out")
if os.path.isfile(p1):
    lines = open(p1, encoding="utf-8", errors="ignore").read().split("\n")
    ai_lines = [l for l in lines if "AI 内部输出" in l or "AI 输出" in l]
    print("  bridge.out 总行数:", len(lines))
    print("  含「AI 内部输出/AI 输出」的行:", len(ai_lines))
    hit = [l for l in ai_lines if any(w in l for w in GIVEUP)]
    print("  其中含推脱词:", len(hit))
    for l in ai_lines[:5]:
        print("    |", l.strip()[:150])
else:
    print("  bridge.out 不存在")

print()
print("=" * 78)
print("二、tool-calls.jsonl 里 qq_send_message 的真实回复（真正发给用户的）")
print("=" * 78)
p2 = os.path.join(BRIDGE, "state", "tool-calls.jsonl")
msgs = []
for line in open(p2, encoding="utf-8", errors="ignore"):
    line = line.strip()
    if not line:
        continue
    try:
        j = json.loads(line)
    except Exception:
        continue
    if j.get("type") != "call":
        continue
    if "qq_send_message" not in str(j.get("tool") or ""):
        continue
    try:
        args = json.loads(j.get("args") or "{}")
    except Exception:
        continue
    m = args.get("messages")
    if m:
        msgs.append((j.get("time", "")[11:19], m))

print("  qq_send_message 消息总数:", len(msgs))
print()
hits = [(t, m) for t, m in msgs if any(w in m for w in GIVEUP)]
print("  含推脱词的消息:", len(hits), "/", len(msgs))
print()
for t, m in hits:
    ws = [w for w in GIVEUP if w in m]
    print("  [%s] 推脱词=%s" % (t, ws))
    print("      %s" % m.replace("\n", " ")[:200])
    print()

print("=" * 78)
print("三、另外：CHALLENGE 误报核查")
print("=" * 78)
CHALLENGE = ["还是没有", "还是有", "没有啊", "不对", "错了", "弄混", "搞错",
             "你是不是", "又翻", "翻了", "还是没", "没找到具体", "给不出准确"]
act = os.path.join(BRIDGE, "state", "qq-activity.log")
rows = [l for l in open(act, encoding="utf-8", errors="ignore").read().split("\n")
        if "消息已入未读" in l and any(w in l for w in CHALLENGE)]
print("  qq-activity.log 里命中 CHALLENGE 的行:", len(rows))
for r in rows:
    ws = [w for w in CHALLENGE if w in r]
    print("    %s  <- %s" % (r.strip()[:120], ws))
