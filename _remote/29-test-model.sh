#!/usr/bin/env bash
# 步骤 29：测试 DSH headless 能否用端砚模型跑通
set -uo pipefail

export INKSTONE_API_KEY='REDACTED_PLACEHOLDER'

echo "=== 1. 验证 patch 语法 ==="
dsh web --dump-config 2>&1 | grep -A5 "deepseek-api-key" | head -20

echo
echo "=== 2. headless 单轮测试（端砚 deepseek-v4.1-flash-1017）==="
cat > /tmp/dsh-test.sh <<'INNER'
#!/bin/bash
export INKSTONE_API_KEY='REDACTED_PLACEHOLDER'
cd /root
timeout 180 dsh headless "只回复四个字：连接成功" --model deepseek-v4.1-flash-1017 > /tmp/dsh-test.log 2>&1
echo "EXIT=$?" >> /tmp/dsh-test.log
INNER
chmod +x /tmp/dsh-test.sh
/tmp/dsh-test.sh
tail -30 /tmp/dsh-test.log
