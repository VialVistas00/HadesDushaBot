#!/usr/bin/env bash
# 步骤 34：关闭 thinking（端砚对 budget_tokens 有硬性下限，DSH 传的值不满足）
set -uo pipefail

KEY="sk-PLACEHOLDER"

echo "=== 1. thinking -> disabled ==="
python3 - <<'PY'
for prof in ('web', 'headless'):
    p = f'/root/.dsh/profiles/{prof}/cordis.patch.yml'
    s = open(p, encoding='utf-8').read()
    s = s.replace('thinking: enabled', 'thinking: disabled')
    s = s.replace('reasoningEffort: high', 'reasoningEffort: off')
    open(p, 'w', encoding='utf-8').write(s)
    print(f'{prof}: thinking=disabled reasoningEffort=off')
PY

echo
echo "=== 2. 验证 ==="
dsh web --dump-config 2>&1 | sed -n '/id: llm-deepseek$/,/apiKeyEnv/p' | head -10

echo
echo "=== 3. 等待限流冷却（20s）==="
sleep 20

echo
echo "=== 4. 测试 ==="
cat > /tmp/t3.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
cd /root
timeout 200 dsh --profile headless "只回复四个字：连接成功" > /tmp/t3.log 2>&1
echo "EXIT=\$?" >> /tmp/t3.log
INNER
chmod +x /tmp/t3.sh
/tmp/t3.sh
tail -20 /tmp/t3.log
