#!/usr/bin/env bash
# 步骤 30：修正 provider id 并设置默认模型 + 测试
set -uo pipefail

PATCH=/root/.dsh/profiles/web/cordis.patch.yml
export INKSTONE_API_KEY='REDACTED_PLACEHOLDER'

echo "=== 1. 查看 agent-default-model 的配置结构 ==="
dsh web --dump-config-schema 2>/dev/null | grep -A40 '"agent-default-model"' | head -45

echo
echo "=== 2. 修正 patch：llm-deepseek id ==="
python3 - <<'PY'
import re
p = '/root/.dsh/profiles/web/cordis.patch.yml'
s = open(p, encoding='utf-8').read()
s = s.replace('- id: deepseek-api-key', '- id: llm-deepseek')
open(p, 'w', encoding='utf-8').write(s)
print("已替换 id")
PY

echo
echo "=== 3. 验证配置 ==="
dsh web --dump-config 2>&1 | grep -A12 '^- id: llm-deepseek$' | head -20

echo
echo "=== 4. headless 测试 ==="
cat > /tmp/dsh-test2.sh <<'INNER'
#!/bin/bash
export INKSTONE_API_KEY='REDACTED_PLACEHOLDER'
cd /root
timeout 200 dsh headless "只回复四个字：连接成功" > /tmp/dsh-test2.log 2>&1
echo "EXIT=$?" >> /tmp/dsh-test2.log
INNER
chmod +x /tmp/dsh-test2.sh
/tmp/dsh-test2.sh
tail -25 /tmp/dsh-test2.log
