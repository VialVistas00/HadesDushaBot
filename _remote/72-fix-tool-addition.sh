#!/usr/bin/env bash
# 步骤 72：修复 tool_addition —— 端砚不接受 DSH 的 toolUpdate: addition-only 扩展
set -uo pipefail

echo "=== 1. 确认字段来源 ==="
grep -n 'tool_addition' /usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-llm-deepseek/lib/*.js 2>/dev/null | head -10

echo
echo "=== 2. 把 models 的 toolUpdate 改成 in-history（不使用 extension）==="
python3 - <<'PY'
import re
for prof in ('web', 'headless'):
    p = f'/root/.dsh/profiles/{prof}/cordis.patch.yml'
    s = open(p, encoding='utf-8').read()
    before = s.count('toolUpdate: addition-only')
    s = s.replace('toolUpdate: addition-only', 'toolUpdate: in-history')
    after = s.count('toolUpdate: in-history')
    open(p, 'w', encoding='utf-8').write(s)
    print(f'{prof}: 替换 {before} 处 -> 现在 in-history {after} 处')
PY

echo
echo "=== 3. 验证配置 ==="
dsh web --dump-config 2>&1 | sed -n '/id: llm-deepseek$/,/^- id: llm-deepseek-account/p' | grep -E 'toolUpdate|id: ' | head -12

echo
echo "=== 4. 重启 DSH + bridge ==="
systemctl restart dsh-web
sleep 25
systemctl restart qq-bridge
sleep 18
journalctl -u qq-bridge --no-pager -n 6 | tail -6
