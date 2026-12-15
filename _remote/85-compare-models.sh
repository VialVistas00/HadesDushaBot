#!/usr/bin/env bash
# 步骤 85：对比候选模型的实际回复质量与速度
set -uo pipefail
KEY="sk-PLACEHOLDER"
EP="https://discovery-api.intern-ai.org.cn/v1/messages"

PROMPT="群里有人问：'杜莎，关刀怎么解锁'。请用一句话、口语化、像群友一样回答（不超过30字）。"

for m in glm-5.3 kimi-k3.1-pro qwen3.8-27b Sage-S2.1-Flash intern-s2 Atria-Dawn; do
  echo "──────────────── $m ────────────────"
  t0=$(date +%s%3N)
  r=$(curl -s --max-time 90 -X POST "$EP" \
    -H "x-api-key: $KEY" -H "anthropic-version: 2023-06-01" -H "Content-Type: application/json" \
    -d "{\"model\":\"$m\",\"max_tokens\":300,\"messages\":[{\"role\":\"user\",\"content\":\"$PROMPT\"}]}" 2>&1)
  t1=$(date +%s%3N)
  echo "$r" | python3 -c "
import json,sys
try:
    d=json.load(sys.stdin)
    if 'error' in d:
        print('  ❌', d['error'].get('message','')[:100]); raise SystemExit
    txt=''.join(c.get('text','') for c in d.get('content',[]) if c.get('type')=='text')
    u=d.get('usage',{})
    print('  回复:', txt.strip()[:120])
    print('  token: in=%s out=%s cache_read=%s' % (u.get('input_tokens'), u.get('output_tokens'), u.get('cache_read_input_tokens')))
except Exception as e:
    print('  解析失败:', e)
"
  echo "  耗时: $((t1-t0)) ms"
  echo
  sleep 2
done
