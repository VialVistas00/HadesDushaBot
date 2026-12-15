#!/usr/bin/env bash
set -uo pipefail

echo "=== 重启 dsh-web + 桥接 ==="
systemctl restart dsh-web.service
for i in $(seq 1 40); do
  curl -sf --max-time 3 http://127.0.0.1:3080/ >/dev/null 2>&1 && { echo "  dsh up"; break; }
  sleep 3
done
python3 -c "import json;json.dump({'sessions':{},'sessionPolicies':{}},open('/root/qq-bridge/state/sessions.json','w'),indent=2)" 2>/dev/null
systemctl restart qq-bridge.service
for i in $(seq 1 30); do
  st=$(systemctl is-active qq-bridge.service 2>/dev/null)
  sub=$(systemctl show qq-bridge.service -p SubState --value 2>/dev/null)
  if [ "$st" = "active" ] && [ "$sub" = "running" ]; then echo "  bridge running"; break; fi
  sleep 8
done

echo
echo "=== MCP 工具清单 ==="
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
              '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
 | timeout 20 python3 /opt/hades-kb/tools/hades_kb_mcp.py \
 | python3 -c "
import sys, json
for line in sys.stdin:
    d = json.loads(line)
    if d.get('id') == 2:
        print('  ', [t['name'] for t in d['result']['tools']])
"

echo
echo "=== 通过 MCP 调 hades_recipe ==="
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
              '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"hades_recipe","arguments":{"query":"矛的第四形态"}}}' \
 | timeout 20 python3 /opt/hades-kb/tools/hades_kb_mcp.py \
 | python3 -c "
import sys, json
for line in sys.stdin:
    d = json.loads(line)
    if d.get('id') == 3:
        print(d['result']['content'][0]['text'][:600])
"

echo
echo "=== 内存 ==="
free -m | sed -n 2p
