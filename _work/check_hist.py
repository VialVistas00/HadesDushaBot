import json
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 433850751


def get(path):
    req = urllib.request.Request(BASE + path,
                                 headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


d = get(f"/get_group_msg_history?group_id={GROUP}&count=12")
msgs = d.get("data", {}).get("messages", [])
print(f"共 {len(msgs)} 条消息\n")
for m in msgs:
    uid = str(m.get("user_id"))
    txt = ""
    for s in (m.get("message") or []):
        if s.get("type") == "text":
            txt += s["data"].get("text", "")
        elif s.get("type") == "at":
            txt += "@" + str(s["data"].get("qq")) + " "
    who = "BOT" if uid == "3040423776" else uid
    if txt.strip():
        print(f"[{who}] {txt[:200]}")
