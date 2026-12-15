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
    # 直接调用发送工具，看它本身能不能工作
    {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
     "params": {"name": "qq_status", "arguments": {}}},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
     "params": {"name": "qq_send_group_message",
                "arguments": {"group_id": 958971920,
                              "message": "[自检] 发送工具连通测试"}}},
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
        rid = d.get("id")
        if rid == 2:
            r = d.get("result", {})
            txt = r.get("content", [{}])[0].get("text", "")
            lines.append("[qq_status] " + txt[:300])
        if rid == 3:
            if "error" in d:
                lines.append("[发送] ERROR: " + str(d["error"])[:400])
            else:
                r = d.get("result", {})
                is_err = r.get("isError")
                txt = r.get("content", [{}])[0].get("text", "")
                lines.append(f"[发送] isError={is_err}")
                lines.append("  " + txt[:400])
    if p.stderr.strip():
        lines.append("STDERR: " + p.stderr[:400])
except Exception as e:
    lines.append(f"EXC: {e}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
