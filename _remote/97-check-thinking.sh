#!/usr/bin/env bash
# 步骤 97：确认 QQ 回复不带思考过程
set -uo pipefail
echo "=== 1. bridge 如何处理模型思考内容 ==="
grep -n -E "thinking|reasoning_content|redacted_thinking" /root/qq-bridge/src/bridge.js | head -12

echo
echo "=== 2. md-to-plain 是否会剥离思考 ==="
grep -n -E "thinking|思考" /root/qq-bridge/src/md-to-plain.js 2>/dev/null | head -5 || echo "  md-to-plain 未处理思考"

echo
echo "=== 3. 最近的 agent 报错 ==="
journalctl -u qq-bridge --no-pager -n 150 | grep -iE "agent 处理出错|TPM|rate limit|超时" | tail -3 || echo "  无 ✅"

echo
echo "=== 4. 近 30 分钟 bridge 活动 ==="
journalctl -u qq-bridge --no-pager --since "30 min ago" | grep -E "唤醒|回复|发送|忽略" | tail -12 | sed 's/.*bridge\] /  /'
