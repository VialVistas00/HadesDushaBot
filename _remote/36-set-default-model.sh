#!/usr/bin/env bash
# 步骤 36：设置 agent-default-model 指向端砚模型
set -uo pipefail

KEY="sk-PLACEHOLDER"

echo "=== 1. 追加 agent-default-model 到 patch ==="
python3 - <<'PY'
block = """
- id: agent-default-model
  config:
    provider: deepseek-official
    model: deepseek-v4.1-flash-1017
"""
for prof in ('web', 'headless'):
    p = f'/root/.dsh/profiles/{prof}/cordis.patch.yml'
    s = open(p, encoding='utf-8').read()
    if 'agent-default-model' not in s:
        s = s.rstrip() + '\n' + block
        open(p, 'w', encoding='utf-8').write(s)
        print(f'{prof}: 已追加 agent-default-model')
    else:
        print(f'{prof}: 已存在')
PY

echo
echo "=== 2. 验证 ==="
dsh web --dump-config 2>&1 | grep -A5 'id: agent-default-model' | head -10

echo
echo "=== 3. 测试 ==="
cat > /tmp/t4.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
cd /root
timeout 240 dsh --profile headless "只回复四个字：连接成功" > /tmp/t4.log 2>&1
echo "EXIT=\$?" >> /tmp/t4.log
INNER
chmod +x /tmp/t4.sh
/tmp/t4.sh
echo "--- 结果 ---"
tail -25 /tmp/t4.log
