#!/usr/bin/env bash
# 步骤 5：安装 DSH（DeepSeek Harness）到服务器
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "=== 当前 npm registry ==="
npm config get registry

echo "=== 查 DSH 包 ==="
for p in "@deepseek-ai/dsh" "@deepseek-ai/deepseek-harness" "deepseek-harness" "dsh"; do
  v=$(npm view "$p" version 2>/dev/null || true)
  echo "$p => ${v:-NONE}"
done
