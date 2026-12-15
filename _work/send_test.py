import json
import base64
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 433850751
BOT = "3040423776"

lines = []


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 headers={"Authorization": "Bearer " + TOK,
                                          "Content-Type": "application/json"},
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode("utf-8")
    except Exception as e:
        return f"EXC {type(e).__name__}: {e}"


# 纯文本（不 @）先验证基础发送
r1 = post("/send_group_msg", {"group_id": GROUP,
                              "message": [{"type": "text", "data": {"text": "[连通测试]"}}]})
lines.append("纯文本: " + r1[:300])

# 带 @
r2 = post("/send_group_msg", {
    "group_id": GROUP,
    "message": [
        {"type": "at", "data": {"qq": BOT}},
        {"type": "text", "data": {"text": " 关羽形态怎么解锁？"}},
    ],
})
lines.append("@提问: " + r2[:300])

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
