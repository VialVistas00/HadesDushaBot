#!/usr/bin/env bash
# 步骤 83：逐个实测端砚各模型的可用性（含限流）
set -uo pipefail
KEY="sk-PLACEHOLDER"
EP="https://discovery-api.intern-ai.org.cn/v1/messages"

MODELS="deepseek-v4.1-flash-1017 glm-5.3 kimi-k3.1-pro qwen3.8-27b Sage-S2.1-Flash Sage-A1.5 intern-s2 Atria-Dawn Agents-A1 Sage-A1.5-Taiyi"

for m in $MODELS; do
  printf '%-26s ' "$m"
  resp=$(curl -s --max-time 60 -X POST "$EP" \
    -H "x-api-key: $KEY" -H "anthropic-version: 2023-06-01" -H "Content-Type: application/json" \
    -d "{\"model\":\"$m\",\"max_tokens\":24,\"messages\":[{\"role\":\"user\",\"content\":\"回两个字：可用\"}]}" 2>&1)

  if echo "$resp" | grep -q '"type":"message"'; then
    txt=$(echo "$resp" | python3 -c "
import json,sys
d=json.load(sys.stdin)
for c in d.get('content',[]):
    if c.get('type')=='text': print(c['text'][:20])
" 2>/dev/null)
    echo "✅ 正常  →  $txt"
  elif echo "$resp" | grep -qi "rate limit\|TPM"; then
    echo "⚠️  限流"
  elif echo "$resp" | grep -qi "not supported\|model_not_available"; then
    echo "❌ 不支持"
  else
    echo "❌ $(echo "$resp" | head -c 120)"
  fi
  sleep 3
done
