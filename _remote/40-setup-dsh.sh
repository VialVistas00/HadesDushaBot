#!/usr/bin/env bash
# 步骤 40：运行 setup-dsh.mjs 安装 qq-chat / qq-chat-v2 预设与 MCP
set -uo pipefail

cd /home/qqbot/qq-bridge

echo "=== 1. setup-dsh.mjs 参数 ==="
head -40 scripts/setup-dsh.mjs 2>/dev/null | grep -E '^//|profile|usage' | head -15

echo
echo "=== 2. 执行安装（web profile）==="
export PATH="/usr/bin:/usr/local/bin:$PATH"
DSH_HOME=/root/.dsh node scripts/setup-dsh.mjs web 2>&1 | tail -40

echo
echo "=== 3. 检查 profile 变化 ==="
cat /root/.dsh/profiles/web/package.json 2>/dev/null
