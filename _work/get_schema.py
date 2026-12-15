import json
import subprocess
import os
import base64

NODE = r"C:\Program Files\nodejs\node.exe"
MCP = r"C:\qq-bridge\src\mcp-onebot-safe.js"

lines = []

env = dict(os.environ)
env["ONEBOT_WS_URL"] = "ws://127.0.0.1:3001/"
env["ONEBOT_HTTP_URL"] = "http://127.0.0.1:3000"
env["ONEBOT_ACCESS_TOKEN"] = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
env["ONEBOT_MESSAGE_FORMAT"] = "array"
env["QQ_BRIDGE_DIR"] = r"C:\qq-bridge"

reqs = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize",
     "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                "clientInfo": {"name": "t", "version": "1"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
    # 拿 qq_send_group_message 的完整 schema
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
]
inp = "\n".join(json.dumps(r, ensure_ascii=False) for r in reqs) + "\n"

try:
    p = subprocess.run([NODE, MCP], input=inp, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=90, env=env)
    for line in p.stdout.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("id") == 2:
            tools = d.get("result", {}).get("tools", [])
            for t in tools:
                n = t.get("name", "")
                if n in ("qq_send_group_message", "qq_reply", "qq_send_message"):
                    lines.append("### " + n)
                    lines.append("  描述: " + (t.get("description") or "")[:200])
                    schema = t.get("inputSchema", {})
                    props = schema.get("properties", {})
                    req = schema.get("required", [])
                    lines.append("  必填: " + str(req))
                    for k, v in props.items():
                        lines.append(f"    {k}: {v.get('type')} — {(v.get('description') or '')[:80]}")
                    lines.append("")
except Exception as e:
    lines.append(f"EXC: {e}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
