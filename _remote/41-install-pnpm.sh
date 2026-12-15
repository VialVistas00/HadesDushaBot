#!/usr/bin/env bash
# 步骤 41：装 pnpm 并完成 dsh plugin install
set -uo pipefail

echo "=== 1. 安装 pnpm ==="
if command -v pnpm >/dev/null 2>&1; then
  pnpm --version
else
  npm i -g pnpm --registry https://registry.npmmirror.com 2>&1 | tail -3
  which pnpm && pnpm --version
fi

echo
echo "=== 2. 重新执行 setup-dsh.mjs ==="
cd /home/qqbot/qq-bridge
export PATH="/usr/bin:/usr/local/bin:$PATH"
DSH_HOME=/root/.dsh node scripts/setup-dsh.mjs web 2>&1 | tail -20

echo
echo "=== 3. 核对 bundle 可解析 ==="
dsh web --dump-config 2>&1 | grep -iE "cannot resolve|qq-mode|qq-agent-presets|error" | head -10
echo "---"
dsh web --dump-config 2>&1 | grep -cE '^- id:'
