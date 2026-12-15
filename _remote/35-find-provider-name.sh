#!/usr/bin/env bash
# 查 provider 注册名 + 设置 agent-default-model
set -uo pipefail

LIB=/usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-llm-deepseek/lib/index.js

echo "=== 1. provider 注册名 ==="
grep -oE 'provider: *"[^"]+"|registerProvider\("[^"]+"|"deepseek-official"' "$LIB" | sort -u | head -10
echo "--- registerDeepSeekProvider 上下文 ---"
grep -n 'registerDeepSeekProvider' "$LIB" | head -5

echo
echo "=== 2. 看 registerDeepSeekProvider 函数体 ==="
awk '/function registerDeepSeekProvider/,/^}/' "$LIB" | head -30

echo
echo "=== 3. agent-default-model 默认值 ==="
grep -rn 'deepseek-official' /usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-base/cordis.patch.yml 2>/dev/null | head -5
grep -rn -A5 'id: agent-default-model' /usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-web-app/cordis.patch.yml 2>/dev/null | head -12
