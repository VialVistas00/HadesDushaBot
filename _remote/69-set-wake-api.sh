#!/usr/bin/env bash
# 步骤 69：用官方 API 设置 wake-config（仅 @ 触发）
set -uo pipefail

CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
KEY="group:958971920"

echo "=== 1. 查接口需要的参数 ==="
sed -n '5370,5420p' /root/qq-bridge/src/bridge.js

echo
echo "=== 2. 调用 wake-config ==="
curl -s --max-time 15 -X POST http://127.0.0.1:3100/api/socialV2/wake-config \
  -H "x-console-token: $CT" -H "Content-Type: application/json" \
  -d "{\"key\":\"$KEY\",\"triggers\":{\"atMention\":true,\"nameMention\":false,\"keywords\":[],\"question\":false,\"poke\":false,\"anyMessage\":false,\"probability\":0,\"speakerIds\":[]}}" | head -c 800

echo
echo
echo "=== 3. 复查 ==="
python3 - <<'PY'
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
for key, conv in d.get('conversations', {}).items():
    if key.startswith('group:'):
        t = conv.get('wakeConfig', {}).get('triggers', {})
        print(f'[{key}]')
        for k in ('atMention','nameMention','keywords','question','poke','anyMessage','probability','speakerIds'):
            print(f'  {k:12} = {t.get(k)}')
PY
