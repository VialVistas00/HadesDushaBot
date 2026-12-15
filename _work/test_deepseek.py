import os
import json
import base64
import urllib.request

lines = []

# 读凭据
cred = r"C:\Users\HPCT\.dsh\.credentials.yaml"
key = None
for l in open(cred, encoding="utf-8", errors="ignore"):
    if "DEEPSEEK_API_KEY" in l:
        key = l.split(":", 1)[1].strip()
        break

lines.append("key_prefix = " + (key[:10] + "..." if key else "(未找到)"))

if key:
    # 调 /models 验证 key 有效性
    req = urllib.request.Request(
        "https://api.deepseek.com/v1/models",
        headers={"Authorization": "Bearer " + key})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read().decode())
            ids = [m.get("id") for m in d.get("data", [])]
            lines.append("可用模型: " + ", ".join(ids))
    except Exception as e:
        lines.append(f"调用失败: {type(e).__name__}: {e}")

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
