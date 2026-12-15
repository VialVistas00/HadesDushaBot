# -*- coding: utf-8 -*-
"""把本轮已处理的那条质疑写进 gaps_handled.json 台账。
key 直接用 scan_gaps.make_key 生成，保证与扫描端完全一致。
"""
import sys, io, os, json, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import scan_gaps as S

LINE = ("[19:35:14] group:433850751 [reserved2] "
        "消息已入未读：@杜莎复活中。。 数据库里貌似把盾3，盾2弄混了")

key = S.make_key("user_challenge", LINE)
print("生成 key:", key)

path = S.HANDLED_PATH
try:
    doc = json.loads(open(path, encoding="utf-8").read())
except Exception:
    doc = {"handled": []}

doc.setdefault("handled", [])
existing = {it.get("key") for it in doc["handled"]}
if key in existing:
    print("[=] 台账里已有该 key，跳过")
else:
    doc["handled"].append({
        "key": key,
        "at": datetime.datetime.now().isoformat(timespec="seconds"),
        "round": "2026-11-26T21:00 巡检轮次",
        "summary": "盾2/盾3 映射核对：源码证明库内映射正确；顺带修了答非所问、"
                   "24 条效果段脏数据、lookup 三处存量缺陷",
        "evidence": "USER 18:09 回答把盾2/盾3说反 -> 19:35 质疑；"
                    "WeaponUpgradeData.lua:208-217/218-227 + HelpText:2973/2958 核对",
    })
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print("[OK] 已记账:", path)

print("台账条数:", len(doc.get("handled", [])))
for it in doc.get("handled", []):
    print("  -", it.get("key"))
    print("    ", it.get("summary", "")[:70])
