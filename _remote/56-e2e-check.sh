#!/usr/bin/env bash
# 步骤 56：端到端实测 —— 通过 OneBot 模拟一条入站私聊，观察 bridge→DSH→回复
set -uo pipefail

TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')
OWNER=2733450423

echo "=== 1. bridge 当前状态 ==="
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 10 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('mode        :', d.get('mode'))
print('dshReady    :', d.get('dshReady'))
print('onebot      :', d.get('onebot',{}).get('connected'), '/', d.get('onebot',{}).get('accountOnline'))
print('ownerQQ     :', d.get('ownerQQ'))
print('allowGroups :', d.get('allowGroups'))
print('allowPrivate:', d.get('allowPrivate'))
"

echo
echo "=== 2. 日志基线行数 ==="
wc -l < /root/qq-bridge/state/bridge.log 2>/dev/null || wc -l < /root/qq-bridge/state/bridge.log

echo
echo "=== 3. bridge 最近日志 ==="
tail -12 /root/qq-bridge/state/bridge.log

echo
echo "=== 4. 服务日志（systemd）==="
journalctl -u qq-bridge --no-pager -n 15 2>/dev/null | tail -15
