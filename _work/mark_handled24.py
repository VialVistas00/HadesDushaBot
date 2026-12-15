# -*- coding: utf-8 -*-
"""把本轮那条误报记账（它已被词表修复排除，记一笔留痕，防将来词表调整后重报）。"""
import sys, io, os, json, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

LINE = ("[23:22:52] group:958971920 [reserved2] "
        "消息已入未读：影之刃0能跟仁王一行就不错了")

key = S.make_key("user_challenge", LINE)
print("key:", key)

doc = {"handled": []}
if os.path.exists(S.HANDLED_PATH):
    doc = json.loads(open(S.HANDLED_PATH, encoding="utf-8").read())
doc.setdefault("handled", [])
existing = {it.get("key") for it in doc["handled"]}

if key in existing:
    print("[=] 已存在，跳过")
else:
    doc["handled"].append({
        "key": key,
        "at": datetime.datetime.now().isoformat(timespec="seconds"),
        "round": "2026-11-27T00:00 巡检轮次",
        "summary": "[误报] 「就不错了」里的「错了」被 CHALLENGE 裸词命中。"
                   "实际是 group:958971920 在闲聊影之刃0/仁王3，bot 未参与（该时段 send_message 0 条）。"
                   "已把裸「错了」改成带上下文的（你错了/说错了/答错了…），"
                   "并给 CHALLENGE_NEG 加 不错/不赖/挺好/还行 + 其它游戏名",
        "evidence": "qq-activity.log 23:21-23:37 该群消息16条，均非 Hades 话题；tool-calls 15:10-15:40 无 send_message",
    })
    with open(S.HANDLED_PATH, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print("[OK] 已记账")

print("台账共 %d 条" % len(doc["handled"]))
