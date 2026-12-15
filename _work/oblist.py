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
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
]
inp = "\n".join(json.dumps(r, ensure_ascii=False) for r in reqs) + "\n"

try:
    p = subprocess.run([NODE, MCP], input=inp, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60, env=env)
    for line in p.stdout.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("id") == 2:
            tools = d.get("result", {}).get("tools", [])
            lines.append("工具数 = " + str(len(tools)))
            # 只看发送类工具
            for t in tools:
                n = t.get("name", "")
                if any(k in n for k in ("send", "reply")):
                    lines.append("  [发送] " + n)
            lines.append("--- 全部工具 ---")
            for t in tools:
                lines.append("  " + t.get("name", ""))
    if p.stderr.strip():
        lines.append("STDERR: " + p.stderr[:400])
except Exception as e:
    lines.append(f"EXC: {e}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
