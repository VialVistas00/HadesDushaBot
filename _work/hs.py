import json
import subprocess
import os
import base64

PY = r"C:\Users\HPCT\tools\python\python.exe"
MCP = r"D:\hades-kb\tools\hades_kb_mcp.py"

env = dict(os.environ)
env["PYTHONIOENCODING"] = "utf-8"

reqs = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize",
     "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                "clientInfo": {"name": "test", "version": "1.0"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
]
inp = "\n".join(json.dumps(r, ensure_ascii=False) for r in reqs) + "\n"

lines = []
try:
    p = subprocess.run([PY, MCP], input=inp, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60, env=env)
    lines.append(f"returncode={p.returncode}")
    if p.stderr.strip():
        lines.append("STDERR: " + p.stderr[:300])
    for line in p.stdout.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("id") == 2:
            tools = d.get("result", {}).get("tools", [])
            lines.append(f"tools_count={len(tools)}")
            for t in tools:
                lines.append("  - " + t.get("name", "?"))
        elif d.get("id") == 1:
            lines.append("init=" + str(d.get("result", {}).get("serverInfo", {})))
except Exception as e:
    lines.append(f"EXC: {e}")

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
