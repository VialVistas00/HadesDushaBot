#!/usr/bin/env bash
# 步骤 89：服务器外网连通性 + QQ 预设里挂了哪些工具
set -uo pipefail

echo "=== 1. 服务器外网可达性 ==="
for u in https://www.bing.com https://www.google.com https://www.baidu.com https://duckduckgo.com https://api.deepseek.com; do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 "$u" 2>/dev/null)
  printf '  %-32s %s\n' "$u" "$code"
done

echo
echo "=== 2. qq-chat 预设里启用的工具 ==="
cat /root/qq-bridge/plugins/qq-agent-presets/presets/qq-chat.patch.yml 2>/dev/null | head -60

echo
echo "=== 3. 预设里的 MCP 服务 ==="
grep -nE "mcp-|web-search|name: '@" /root/qq-bridge/plugins/qq-agent-presets/presets/qq-chat.patch.yml 2>/dev/null | head -20
