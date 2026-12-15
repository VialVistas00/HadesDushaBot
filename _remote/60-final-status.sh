#!/usr/bin/env bash
set -uo pipefail
echo "=== 服务状态 ==="
for s in xvfb-qq neronet dsh-web qq-bridge; do
  printf '%-12s %s\n' "$s" "$(systemctl is-active "$s")"
done
echo
echo "=== 端口 ==="
ss -lntp 2>/dev/null | grep -E ':3000|:3001|:3080|:3100' | awk '{print $4}'
echo
echo "=== NeroNet ==="
curl -s --max-time 5 http://127.0.0.1:5100/status
echo
echo
echo "=== bridge ==="
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 5 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('mode=%s dshReady=%s onebot=%s/%s' % (d.get('mode'), d.get('dshReady'), ob.get('connected'), ob.get('accountOnline')))
"
echo
echo "=== 内存 ==="
free -m | head -3
