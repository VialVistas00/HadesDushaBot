#!/usr/bin/env bash
# 步骤 98：当前完整状态
set -uo pipefail

echo "═══ 服务 ═══"
for s in xvfb-qq neronet dsh-web qq-bridge; do
  printf '  %-12s %s\n' "$s" "$(systemctl is-active $s)"
done

echo
echo "═══ 在线 ═══"
curl -s --max-time 8 http://127.0.0.1:5100/status | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('  NeroNet : ready=%s native=%s bound=%s' % (d.get('ready'), d.get('nativeConnected'), d.get('accountBound')))
"
TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')
printf '  QQ      : '
curl -s --max-time 10 -X POST http://127.0.0.1:3000/get_status -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"}' 2>/dev/null | head -c 120
echo
printf '  账号    : '
curl -s --max-time 10 -X POST "http://127.0.0.1:3000/get_login_info" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" --data-raw '{}' 2>/dev/null | head -c 150
echo

CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
echo
echo "═══ bridge ═══"
curl -s --max-time 8 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('  mode=%s dshReady=%s onebot=%s/%s good=%s' % (d.get('mode'),d.get('dshReady'),ob.get('connected'),ob.get('accountOnline'),ob.get('good')))
print('  lastPacket=%s %sms ago' % (ob.get('lastPacketKind'), ob.get('lastPacketAgoMs')))
"

echo
echo "═══ 模型 ═══"
python3 -c "
import json
c=json.load(open('/root/qq-bridge/config.json'))
print('  model     :', c['dsh']['model'])
print('  webSearch :', c['webSearch']['provider'], '(服务器不通 Google/DDG)')
print('  proactive :', c['social']['proactiveEnabled'], '/', c['socialV2']['proactive']['enabled'])
"

echo
echo "═══ 限制 ═══"
/root/qq-bridge/ops/restrictions.sh show | head -14

echo
echo "═══ 资源 ═══"
free -m | sed 's/^/  /'
echo "  负载: $(uptime | sed 's/.*load average: //')"
