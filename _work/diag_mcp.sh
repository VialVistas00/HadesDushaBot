#!/usr/bin/env bash
set -uo pipefail
echo "=== 1. 全新进程直接 import ==="
cd /tmp
python3 -c "
import sys
sys.path.insert(0, '/opt/hades-kb/tools')
import recipe_lookup
print('  module file:', recipe_lookup.__file__)
print('  has kind_summary:', hasattr(recipe_lookup, 'kind_summary'))
print('  has list_all:', hasattr(recipe_lookup, 'list_all'))
"

echo
echo "=== 2. MCP 文件的真实内容 ==="
sed -n '150,170p' /opt/hades-kb/tools/hades_kb_mcp.py

echo
echo "=== 3. 是否存在多个 hades_kb_mcp.py ==="
find / -name "hades_kb_mcp.py" -not -path "*/proc/*" 2>/dev/null
find / -name "recipe_lookup.py" -not -path "*/proc/*" 2>/dev/null

echo
echo "=== 4. MCP 直接运行（不经过 /tmp/mcp_check.sh）==="
printf '%s\n' \
 '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
 '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"hades_recipe","arguments":{"query":"关羽"}}}' \
 | timeout 20 python3 /opt/hades-kb/tools/hades_kb_mcp.py 2>&1 | tail -2
