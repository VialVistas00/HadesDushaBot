#!/usr/bin/env bash
set -uo pipefail
echo "=== 服务状态 ==="
for s in xvfb-qq neronet dsh-web qq-bridge; do
  printf '%-12s %s\n' "$s" "$(systemctl is-active "$s")"
done

echo
echo "=== bridge 日志（最近 12 行）==="
journalctl -u qq-bridge --no-pager -n 12 | tail -12

echo
echo "=== DSH 日志（错误）==="
journalctl -u dsh-web --no-pager -n 20 | grep -iE "error|fail|tool_addition" | tail -8 || echo "无错误"

echo
echo "=== bridge API ==="
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 8 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('mode=%s dshReady=%s onebot=%s/%s' % (d.get('mode'), d.get('dshReady'), ob.get('connected'), ob.get('accountOnline')))
" 2>/dev/null || echo "无法连接 bridge"
