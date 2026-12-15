#!/usr/bin/env bash
# 步骤 31：用 DEEPSEEK_API_KEY 环境变量 + agent-default-model 指向端砚模型
set -uo pipefail

PATCH=/root/.dsh/profiles/web/cordis.patch.yml
KEY="sk-PLACEHOLDER"
export DEEPSEEK_API_KEY="$KEY"

echo "=== 1. 让 provider 读 DEEPSEEK_API_KEY ==="
python3 - <<'PY'
p = '/root/.dsh/profiles/web/cordis.patch.yml'
s = open(p, encoding='utf-8').read()
s = s.replace('apiKeyEnv: INKSTONE_API_KEY', 'apiKeyEnv: DEEPSEEK_API_KEY')
open(p, 'w', encoding='utf-8').write(s)
print('已改为 DEEPSEEK_API_KEY')
PY

echo
echo "=== 2. 查 agent-default-model 配置字段 ==="
dsh web --dump-config-schema 2>/dev/null | python3 -c "
import sys, json
d = json.load(sys.stdin)
for c in d.get('configs', d.get('\$defs', {}).values()) if isinstance(d.get('configs', None), dict) else []:
    pass
" 2>/dev/null
dsh web --dump-config-schema 2>/dev/null | grep -o '\"config9\".\{0,400\}' | head -3

echo
echo "=== 3. 写入 ~/.bashrc ==="
grep -q "DEEPSEEK_API_KEY" /root/.bashrc || echo "export DEEPSEEK_API_KEY=\"$KEY\"" >> /root/.bashrc

echo
echo "=== 4. headless 测试 ==="
cat > /tmp/dsh-test3.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
cd /root
timeout 200 dsh headless "只回复四个字：连接成功" > /tmp/dsh-test3.log 2>&1
echo "EXIT=\$?" >> /tmp/dsh-test3.log
INNER
chmod +x /tmp/dsh-test3.sh
/tmp/dsh-test3.sh
tail -25 /tmp/dsh-test3.log
