#!/usr/bin/env bash
# 步骤 88：验证 DSH 用新模型能正常应答
set -uo pipefail
KEY="sk-PLACEHOLDER"

echo "=== 1. 确认配置 ==="
dsh web --dump-config 2>&1 | sed -n '/id: agent-default-model/,/^# ==/p' | head -6
echo "--- bridge ---"
python3 -c "import json;c=json.load(open('/root/qq-bridge/config.json'));print('model =',c['dsh']['model'])"

echo
echo "=== 2. headless 实测（新模型）==="
cat > /tmp/n.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
cd /root
timeout 200 dsh --profile headless "用一句话回答：关刀怎么解锁" > /tmp/n.log 2>&1
echo "EXIT=\$?" >> /tmp/n.log
INNER
chmod +x /tmp/n.sh
/tmp/n.sh
tail -8 /tmp/n.log

echo
echo "=== 3. bridge 端到端（查看是否还有报错）==="
journalctl -u qq-bridge --no-pager -n 100 | grep -iE "agent 处理出错|TPM|rate limit" | tail -3 || echo "  无错误 ✅"
