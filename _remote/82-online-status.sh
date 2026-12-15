#!/usr/bin/env bash
set -uo pipefail

echo "═══ systemd 服务 ═══"
for s in xvfb-qq neronet dsh-web qq-bridge; do
  st=$(systemctl is-active "$s" 2>/dev/null)
  since=$(systemctl show -p ActiveEnterTimestamp --value "$s" 2>/dev/null)
  printf '  %-12s %-12s %s\n' "$s" "$st" "$since"
done

echo
echo "═══ QQ / OneBot ═══"
ST=$(curl -s --max-time 8 http://127.0.0.1:5100/status 2>/dev/null)
echo "  NeroNet: $ST"

TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json 2>/dev/null | head -1 | sed 's/.*: *"//;s/"//')
echo -n "  get_login_info: "
curl -s --max-time 10 -X POST http://127.0.0.1:3000/get_login_info -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"}' 2>/dev/null | head -c 300
echo

echo -n "  在线状态(get_status): "
curl -s --max-time 10 -X POST http://127.0.0.1:3000/get_status -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}' 2>/dev/null | head -c 300
echo

echo
echo "═══ bridge ═══"
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 8 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" 2>/dev/null | python3 -c "
import json,sys
d=json.load(sys.stdin)
ob=d.get('onebot',{})
print('  mode        :', d.get('mode'))
print('  dshReady    :', d.get('dshReady'))
print('  onebot      : connected=%s online=%s good=%s' % (ob.get('connected'), ob.get('accountOnline'), ob.get('good')))
print('  lastPacket  :', ob.get('lastPacketKind'), '/', ob.get('lastPacketAgoMs'), 'ms ago')
print('  ownerQQ     :', d.get('ownerQQ'))
print('  allowGroups :', d.get('allowGroups'))
print('  allowPrivate:', d.get('allowPrivate'))
" 2>/dev/null || echo "  (bridge API 无响应)"

echo
echo "═══ 进程与资源 ═══"
echo -n "  QQ 进程数: "; pgrep -c -f "/opt/QQ/qq" 2>/dev/null || echo 0
echo -n "  QQ 主进程: "; pgrep -f "^/opt/QQ/qq$" | head -1
echo "  内存:"; free -m | sed 's/^/    /'
echo "  负载: $(uptime | sed 's/.*load average: //')"

echo
echo "═══ 端口 ═══"
ss -lntp 2>/dev/null | grep -E ':3000|:3001|:3080|:3100|:5099|:5100' | awk '{print "  "$4}'

echo
echo "═══ 最近日志（bridge 10 行）═══"
journalctl -u qq-bridge --no-pager -n 10 2>/dev/null | sed 's/.*bridge\] /  /' | tail -10
