#!/usr/bin/env bash
# 步骤 68：查控制台 API 里设置 wakeConfig 的接口
set -uo pipefail
cd /root/qq-bridge/src

echo "=== setWakeConfig / wake 相关 API 路由 ==="
grep -n -E "'/api/[^']*wake[^']*'|\"/api/[^\"]*wake[^\"]*\"" bridge.js | head -20

echo
echo "=== setWakeConfig 工具实现 ==="
grep -n -B3 -A30 'setWakeConfig' bridge.js | head -60
