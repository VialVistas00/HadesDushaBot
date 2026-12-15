import json
import base64
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
OWNER = 2733450423

lines = []


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 headers={"Authorization": "Bearer " + TOK,
                                          "Content-Type": "application/json"},
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode()[:300]
    except Exception as e:
        return f"EXC: {e}"


# 私聊测试（不受群禁言影响）
r = post("/send_private_msg", {
    "user_id": OWNER,
    "message": [{"type": "text", "data": {"text": "[私聊测试] 关羽形态怎么解锁？"}}],
})
lines.append("private_send=" + r)

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
