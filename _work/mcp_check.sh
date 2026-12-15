#!/usr/bin/env bash
# 只测试，不安装
echo "=== MCP hades_recipe 测试 ==="
printf '%s\n' \
 '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
 '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"hades_recipe","arguments":{"query":"矛的第四形态"}}}' \
 '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"hades_recipe","arguments":{"query":"贝奥武夫"}}}' \
 '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"hades_recipe","arguments":{"query":"喀耳刻形态"}}}' \
 '{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"hades_recipe","arguments":{"query":"不存在的词xyz"}}}' \
 | timeout 25 python3 /opt/hades-kb/tools/hades_kb_mcp.py > /tmp/mcp_out.txt 2>&1

python3 - <<'PY'
import json
for line in open('/tmp/mcp_out.txt', encoding='utf-8'):
    line = line.strip()
    if not line.startswith('{'):
        continue
    d = json.loads(line)
    if d.get('id') in (3, 4, 5, 6):
        print(f"--- id {d['id']} ---")
        print(d['result']['content'][0]['text'][:400])
        print()
PY
