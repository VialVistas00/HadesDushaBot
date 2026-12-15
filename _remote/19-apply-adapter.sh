#!/usr/bin/env bash
# 步骤 19：部署 qq-bridge + 应用 NeroNet 适配器
set -uo pipefail

echo "=== 1. 准备 qq-bridge 目录 ==="
BRIDGE=/home/qqbot/qq-bridge
mkdir -p "$BRIDGE"

echo "=== 2. 用 NeroNet 自带适配器改造 ==="
NERO=/home/qqbot/NeroNet
cd "$NERO"
"/home/qqbot/NeroNet/node" integrations/qq-bridge/adapter/apply-adapter.mjs "$BRIDGE" 2>&1 | tail -20

echo
echo "=== 3. 结果 ==="
ls -l "$BRIDGE" 2>/dev/null | head -15
echo "--- src ---"
ls -l "$BRIDGE/src" 2>/dev/null | head -10

echo
echo "=== 4. 权限 ==="
chown -R qqbot:qqbot "$BRIDGE"
