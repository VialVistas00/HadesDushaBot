#!/usr/bin/env bash
# 步骤 76：验证 tool_addition 修复 —— 用 DSH 跑一轮带工具的对话
set -uo pipefail
export DEEPSEEK_API_KEY='REDACTED_PLACEHOLDER'

echo "=== 1. 确认配置已改 ==="
dsh web --dump-config 2>&1 | grep -c 'toolUpdate: in-history'

echo
echo "=== 2. headless 跑一轮（会带工具）==="
cat > /tmp/tool-test.sh <<'INNER'
#!/bin/bash
export DEEPSEEK_API_KEY='REDACTED_PLACEHOLDER'
cd /root
timeout 180 dsh --profile headless "用一句话回答：1+1等于几" > /tmp/tool-test.log 2>&1
echo "EXIT=$?" >> /tmp/tool-test.log
INNER
chmod +x /tmp/tool-test.sh
/tmp/tool-test.sh
tail -15 /tmp/tool-test.log

echo
echo "=== 3. bridge 近期有无 agent 错误 ==="
journalctl -u qq-bridge --no-pager -n 40 | grep -iE "agent 处理出错|tool_addition|validation" | tail -5 || echo "无模型错误"
