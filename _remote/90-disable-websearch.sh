#!/usr/bin/env bash
# 步骤 90：务实方案 —— 关掉联网搜索，避免模型反复重试耗尽时间
set -uo pipefail

echo "=== 1. 当前 webSearch 配置 ==="
python3 -c "
import json
c=json.load(open('/root/qq-bridge/config.json'))
w=c.get('webSearch',{})
for k in ('provider','apiKey','apiKeyEnv','baseURL','model'):
    v=w.get(k)
    if 'ey' in k and v: v = v[:6]+'...'
    print(f'  {k}: {v!r}')
"

echo
echo "=== 2. 关闭 webSearch（服务器无法访问 Google/DDG/Bing）==="
python3 - <<'PY'
import json
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))
c.setdefault('webSearch', {})
c['webSearch']['provider'] = 'off'
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('  webSearch.provider -> off')
PY

echo
echo "=== 3. 改预设人格：删掉“主动联网搜索”相关段落 ==="
cp /root/qq-bridge/dsh/agent-presets/qq-chat/preset.yml /root/qq-bridge/dsh/agent-presets/qq-chat/preset.yml.bak-$(date +%Y%m%d-%H%M%S) 2>/dev/null
ls /root/qq-bridge/dsh/agent-presets/qq-chat/ 2>/dev/null
