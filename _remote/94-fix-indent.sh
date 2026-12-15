#!/usr/bin/env bash
# 步骤 94：修正缩进并重新生成预设
set -uo pipefail
F=/root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml

python3 - <<'PY'
p = '/root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml'
lines = open(p, encoding='utf-8').read().split('\n')
out = []
for ln in lines:
    if ln.startswith(' - 【本机没有联网能力】'):
        ln = '      ' + ln.lstrip()
    out.append(ln)
open(p, 'w', encoding='utf-8').write('\n'.join(out))
print('已修正缩进为 6 空格')
PY

echo
echo "=== 1. YAML 校验 ==="
node -e "
const yaml = require('/root/qq-bridge/node_modules/js-yaml');
const fs = require('fs');
try {
  const d = yaml.load(fs.readFileSync('$F','utf8'));
  console.log('YAML OK');
} catch(e) { console.log('错误:', e.message.split('\n')[0]); process.exit(1); }
"

echo
echo "=== 2. 重新生成 patch ==="
cd /root/qq-bridge
node scripts/build-agent-preset-patches.mjs 2>&1 | tail -5

echo
echo "=== 3. 应用到 DSH ==="
DSH_HOME=/root/.dsh node scripts/setup-dsh.mjs web 2>&1 | grep -E "preset patch|plugin.*install|检查通过" | head -5

echo
echo "=== 4. 验证 persona 里已无联网指令 ==="
grep -c "本机没有联网能力" /root/qq-bridge/plugins/qq-agent-presets/presets/qq-chat.patch.yml
grep -c "多走几步" /root/qq-bridge/plugins/qq-agent-presets/presets/qq-chat.patch.yml || echo "  已无「多走几步」✅"
