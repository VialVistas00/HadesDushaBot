#!/usr/bin/env bash
# 步骤 33：修 thinking / reasoningEffort（端砚要求 budget_tokens >= 1024）
set -uo pipefail

KEY="sk-PLACEHOLDER"

echo "=== 1. 写入 thinking + reasoningEffort + maxTokens ==="
python3 - <<'PY'
for prof in ('web', 'headless'):
    p = f'/root/.dsh/profiles/{prof}/cordis.patch.yml'
    s = open(p, encoding='utf-8').read()
    if 'thinking:' not in s:
        s = s.replace(
            '  config:\n    baseURL: https://discovery-api.intern-ai.org.cn\n',
            '  config:\n    baseURL: https://discovery-api.intern-ai.org.cn\n'
            '    thinking: enabled\n'
            '    reasoningEffort: high\n'
            '    maxTokens: 8192\n'
            '    defaultContextWindow: 1000000\n'
        )
        open(p, 'w', encoding='utf-8').write(s)
        print(f'{prof}: 已写入 thinking/maxTokens')
    else:
        print(f'{prof}: 已存在')
PY

echo
echo "=== 2. 验证配置 ==="
dsh web --dump-config 2>&1 | sed -n '/id: llm-deepseek$/,/models:/p' | head -10

echo
echo "=== 3. 等待 TPM 限流恢复（30 秒）==="
sleep 30

echo
echo "=== 4. headless 测试 ==="
cat > /tmp/t2.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
cd /root
timeout 200 dsh --profile headless "只回复四个字：连接成功" > /tmp/t2.log 2>&1
echo "EXIT=\$?" >> /tmp/t2.log
INNER
chmod +x /tmp/t2.sh
/tmp/t2.sh
tail -20 /tmp/t2.log
