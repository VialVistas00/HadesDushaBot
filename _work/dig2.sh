#!/usr/bin/env bash
set -uo pipefail
echo "=== /opt/hades-kb/tools/hades_kb_mcp.py 是否还含 list_all ==="
grep -c 'list_all' /opt/hades-kb/tools/hades_kb_mcp.py || echo "0 (已无)"
echo
echo "=== 该文件 tool_recipe 的实际内容 ==="
sed -n '/def tool_recipe/,/^def /p' /opt/hades-kb/tools/hades_kb_mcp.py | head -20
echo
echo "=== 所有 hades_kb_mcp.py ==="
find / -name "hades_kb_mcp.py" -not -path "/proc/*" 2>/dev/null
echo
echo "=== 直接跑，看 sys.path 命中哪个 ==="
python3 -c "
import sys
sys.path.insert(0, '/opt/hades-kb/tools')
import hades_kb_mcp as m
print('  MCP module file:', m.__file__)
import inspect
src = inspect.getsource(m.tool_recipe)
print('  含 list_all:', 'list_all' in src)
print('  含 kind_summary:', 'kind_summary' in src)
"
