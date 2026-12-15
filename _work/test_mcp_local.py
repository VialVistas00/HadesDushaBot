import json, subprocess, sys, os

SERVER = r"D:\数据文件\项目\Hades杜莎bot\hades-kb\tools\hades_kb_mcp.py"
env = dict(os.environ)
env.update({
    "PYTHONIOENCODING": "utf-8",
    "HADES_KB_DIR": r"D:\数据文件\项目\Hades杜莎bot\hades-kb",
    "HADES_KB_API": "http://127.0.0.1:8137",
    "HADES_KB_TOKEN": "localdev",
})

reqs = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
    {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
     "params": {"name": "hades_recipe", "arguments": {"query": "矛的第四形态"}}},
    {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
     "params": {"name": "hades_search", "arguments": {"query": "银颅 特殊", "game": "hades2", "limit": 2}}},
    {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
     "params": {"name": "hades_recipe", "arguments": {"query": "完全不存在xyz"}}},
]
inp = "\n".join(json.dumps(r, ensure_ascii=False) for r in reqs) + "\n"
p = subprocess.run([sys.executable, SERVER], input=inp, capture_output=True,
                   text=True, encoding="utf-8", timeout=180, env=env)
if p.stderr.strip():
    print("STDERR:", p.stderr[:400])

for line in p.stdout.splitlines():
    d = json.loads(line)
    rid = d.get("id")
    if "error" in d:
        print(f"#{rid} ERROR {d['error']}")
        continue
    res = d["result"]
    if rid == 2:
        print("tools:", [t["name"] for t in res["tools"]])
    elif rid == 1:
        print("init ok")
    else:
        txt = res["content"][0]["text"]
        print(f"\n--- #{rid} ---")
        print(txt[:400])
