#!/usr/bin/env bash
set -uo pipefail
echo "=== 部署前内存 ==="
free -m | sed -n 2p

echo
echo "=== 安装 ==="
install -m 644 /tmp/recipe_lib.json /opt/hades-kb/index/recipe_lib.json
install -m 755 /tmp/recipe_lookup.py /opt/hades-kb/tools/recipe_lookup.py
install -m 755 /tmp/hades_kb_mcp.py /opt/hades-kb/tools/hades_kb_mcp.py
ls -l /opt/hades-kb/index/recipe_lib.json

echo
echo "=== 语法检查 ==="
python3 -m py_compile /opt/hades-kb/tools/recipe_lookup.py /opt/hades-kb/tools/hades_kb_mcp.py && echo "  OK"

echo
echo "=== 内存占用实测（单次查询）==="
cd /opt/hades-kb
/usr/bin/time -f "  峰值内存: %M KB  耗时: %e s" python3 tools/recipe_lookup.py "关羽" > /tmp/o.txt 2>/tmp/e.txt
cat /tmp/e.txt
head -6 /tmp/o.txt

echo
echo "=== 部署后内存 ==="
free -m | sed -n 2p
