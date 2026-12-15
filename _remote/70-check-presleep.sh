#!/usr/bin/env bash
# 步骤 70：查清 config 层级 + 如何绕过 preSleep 限制
set -uo pipefail
cd /root/qq-bridge/src

echo "=== 1. preSleep 检查逻辑 ==="
grep -n -B8 -A12 'preSleepWaitRemainingMs' bridge.js | head -50

echo
echo "=== 2. 该检查是否只对 agent 生效 ==="
grep -n -E 'x-agent-token' bridge.js | sed -n '1,20p'
