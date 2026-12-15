#!/usr/bin/env bash
# 步骤 1：安装 Node.js（NodeSource 24.x，与 DSH 0.2.2 要求的 >=24.9 对齐）
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "=== 现有 node ==="
which node || echo "no node"

if command -v node >/dev/null 2>&1; then
  V=$(node -v)
  echo "已存在 node $V"
fi

echo "=== 安装依赖 ==="
apt-get install -y -qq ca-certificates curl gnupg xz-utils >/dev/null 2>&1 || true

echo "=== 添加 NodeSource 源（24.x） ==="
mkdir -p /etc/apt/keyrings
if [ ! -f /etc/apt/keyrings/nodesource.gpg ]; then
  curl -fsSL --max-time 60 https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key \
    | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg
fi
echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_24.x nodistro main" \
  > /etc/apt/sources.list.d/nodesource.list

apt-get update -qq 2>&1 | tail -2 || true
apt-get install -y -qq nodejs 2>&1 | tail -5

echo "=== 结果 ==="
node -v
npm -v
which node npm
