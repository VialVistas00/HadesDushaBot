import json
import base64
import urllib.request
import urllib.error

TOK = "svZWNPeMj6zmd34mEwGFW4hf19tSDuQuT9axigLNRlk"
BASE = "http://127.0.0.1:3080"

lines = []


def try_get(path, headers=None):
    h = {"Authorization": "Bearer " + TOK}
    if headers:
        h.update(headers)
    req = urllib.request.Request(BASE + path, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            body = r.read().decode("utf-8", "replace")
            return r.status, body[:400]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:300]
    except Exception as e:
        return "EXC", str(e)[:200]


for p in ["/api/health", "/api/status", "/api/mcp", "/api/tools", "/api/sessions",
          "/api/rpc", "/api/v1/status"]:
    st, body = try_get(p)
    lines.append(f"{p} -> {st} {body[:150]}")

# 带 cookie 方式
lines.append("--- 带 Cookie ---")
for p in ["/api/health"]:
    st, body = try_get(p, {"Cookie": "dsh_token=" + TOK})
    lines.append(f"{p} (cookie) -> {st} {body[:150]}")

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
