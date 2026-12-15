#!/usr/bin/env bash
set -uo pipefail
cd /root/qq-bridge
echo "=== 1. 生成 patch 的完整错误 ==="
node scripts/build-agent-preset-patches.mjs 2>&1 | head -20

echo
echo "=== 2. YAML 语法校验 ==="
node -e "
const yaml = require('/root/qq-bridge/node_modules/js-yaml');
const fs = require('fs');
try {
  yaml.load(fs.readFileSync('/root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml','utf8'));
  console.log('YAML OK');
} catch(e) {
  console.log('YAML 错误:', e.message);
}
" 2>&1 | head -10

echo
echo "=== 3. 出问题的行附近 ==="
sed -n '36,42p' /root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml | cat -A | cut -c1-120
