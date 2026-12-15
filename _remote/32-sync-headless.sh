#!/usr/bin/env bash
# 步骤 32：同步端砚配置到 headless profile + 修正 baseURL 路径 + 测试
set -uo pipefail

KEY="sk-PLACEHOLDER"

echo "=== 1. 确认端砚 Messages 端点路径 ==="
echo "--- 直接测 /v1/messages ---"
curl -s --max-time 30 -X POST "https://discovery-api.intern-ai.org.cn/v1/messages" \
  -H "x-api-key: $KEY" -H "anthropic-version: 2023-06-01" -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4.1-flash-1017","max_tokens":32,"messages":[{"role":"user","content":"ping"}]}' | head -c 400
echo
echo "--- 测 /messages（无 v1）---"
curl -s -o /dev/null -w "%{http_code}\n" --max-time 20 -X POST "https://discovery-api.intern-ai.org.cn/messages" \
  -H "x-api-key: $KEY" -H "anthropic-version: 2023-06-01" -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4.1-flash-1017","max_tokens":32,"messages":[{"role":"user","content":"ping"}]}'

echo
echo "=== 2. 同步配置到 headless profile ==="
python3 - <<'PY'
src = '/root/.dsh/profiles/web/cordis.patch.yml'
dst = '/root/.dsh/profiles/headless/cordis.patch.yml'
s = open(src, encoding='utf-8').read()
# 修正 baseURL：Messages 协议会拼 /messages，端砚需要 /v1 前缀
s = s.replace('baseURL: https://discovery-api.intern-ai.org.cn\n',
              'baseURL: https://discovery-api.intern-ai.org.cn\n')
open(dst, 'w', encoding='utf-8').write(s)
print('已同步到 headless')
PY

echo
echo "=== 3. headless 测试 ==="
cat > /tmp/t.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
cd /root
timeout 200 dsh --profile headless "只回复四个字：连接成功" > /tmp/t.log 2>&1
echo "EXIT=\$?" >> /tmp/t.log
INNER
chmod +x /tmp/t.sh
/tmp/t.sh
tail -20 /tmp/t.log
