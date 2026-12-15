import json
import subprocess
import os
import base64

PY = r"C:\Users\HPCT\tools\python\python.exe"
MCP = r"D:\hades-kb\tools\hades_kb_mcp.py"

lines = []

# 模拟 DSH 传给 MCP 的环境变量（与 profile patch 一致）
env = dict(os.environ)
env["HADES_KB_API"] = "http://127.0.0.1:8137"
env["HADES_KB_TOKEN"] = "vmdev"
env["HADES_KB_DIR"] = r"D:\hades-kb"
env["PYTHONIOENCODING"] = "utf-8"

reqs = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize",
     "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                "clientInfo": {"name": "verify", "version": "1.0"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
     "params": {"name": "hades_recipe", "arguments": {"query": "关羽形态怎么解锁"}}},
]
inp = "\n".join(json.dumps(r, ensure_ascii=False) for r in reqs) + "\n"

try:
    p = subprocess.run([PY, MCP], input=inp, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=90, env=env)
    for line in p.stdout.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("id") == 2:
            if "error" in d:
                lines.append("TOOL_ERROR: " + str(d["error"])[:300])
            else:
                txt = d["result"]["content"][0]["text"]
                lines.append("TOOL_OK, 返回长度=" + str(len(txt)))
                lines.append("--- 前 600 字 ---")
                lines.append(txt[:600])
    if p.stderr.strip():
        lines.append("STDERR: " + p.stderr[:300])
except Exception as e:
    lines.append(f"EXC: {e}")

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
