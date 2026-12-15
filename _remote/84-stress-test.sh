#!/usr/bin/env bash
# 步骤 84：并发压力测试 —— 找出各模型的 TPM/RPM 上限
set -uo pipefail
KEY="sk-PLACEHOLDER"
EP="https://discovery-api.intern-ai.org.cn/v1/messages"

test_model () {
  local m="$1"
  local ok=0 fail=0
  for i in 1 2 3 4 5; do
    r=$(curl -s --max-time 45 -X POST "$EP" \
      -H "x-api-key: $KEY" -H "anthropic-version: 2023-06-01" -H "Content-Type: application/json" \
      -d "{\"model\":\"$m\",\"max_tokens\":200,\"messages\":[{\"role\":\"user\",\"content\":\"用三句话介绍一下你自己\"}]}" 2>&1)
    if echo "$r" | grep -q '"type":"message"'; then ok=$((ok+1)); else
      fail=$((fail+1))
      echo "    失败样本: $(echo "$r" | head -c 100)"
    fi
  done
  printf '%-26s 成功 %d/5\n' "$m" "$ok"
}

echo "=== 连续 5 次请求（间隔 2 秒）==="
for m in deepseek-v4.1-flash-1017 glm-5.3 kimi-k3.1-pro qwen3.8-27b Sage-S2.1-Flash intern-s2 Atria-Dawn; do
  test_model "$m"
  sleep 2
done
