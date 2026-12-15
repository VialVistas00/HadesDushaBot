#!/usr/bin/env bash
# 步骤 57：重启 bridge 重连 NeroNet + 加固启动顺序
set -uo pipefail

echo "=== 1. 重启 bridge ==="
systemctl restart qq-bridge
sleep 25

echo
echo "=== 2. bridge 日志 ==="
journalctl -u qq-bridge --no-pager -n 20 | tail -20

echo
echo "=== 3. 状态 ==="
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 10 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('mode      :', d.get('mode'))
print('dshReady  :', d.get('dshReady'))
ob = d.get('onebot',{})
print('onebot    : connected=%s online=%s good=%s' % (ob.get('connected'), ob.get('accountOnline'), ob.get('good')))
"
