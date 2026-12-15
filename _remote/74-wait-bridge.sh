#!/usr/bin/env bash
set -uo pipefail

echo "=== 1. 等待 bridge 进入 running（最多 120s）==="
for i in $(seq 1 20); do
  st=$(systemctl is-active qq-bridge 2>/dev/null)
  if [ "$st" = "active" ]; then
    echo "active（$((i*6))s）"
    break
  fi
  sleep 6
done
systemctl is-active qq-bridge

echo
echo "=== 2. 日志 ==="
journalctl -u qq-bridge --no-pager -n 10 | tail -10

echo
echo "=== 3. 状态 ==="
sleep 3
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 8 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('mode=%s dshReady=%s onebot=%s/%s' % (d.get('mode'), d.get('dshReady'), ob.get('connected'), ob.get('accountOnline')))
print('allowGroups=%s  allowPrivate=%s' % (d.get('allowGroups'), d.get('allowPrivate')))
" 2>/dev/null || echo "bridge 还没起来"
