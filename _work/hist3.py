import json
import base64
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 433850751


def get(path):
    req = urllib.request.Request(BASE + path,
                                 headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


d = get(f"/get_group_msg_history?group_id={GROUP}&count=14")
msgs = d.get("data", {}).get("messages", [])
out = [f"共 {len(msgs)} 条"]
for m in msgs:
    uid = str(m.get("user_id"))
    parts = []
    for s in (m.get("message") or []):
        t = s.get("type")
        if t == "text":
            parts.append(s["data"].get("text", ""))
        elif t == "at":
            parts.append("@[" + str(s["data"].get("qq")) + "]")
        elif t == "image":
            parts.append("[img]")
    txt = "".join(parts).strip()
    if not txt:
        continue
    who = "BOT" if uid == "3040423776" else uid
    out.append(f"[{who}] {txt[:160]}")

# 用 base64 输出，避免任何编码问题
raw = "\n".join(out).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
