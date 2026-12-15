#!/usr/bin/env bash
set -uo pipefail
ONEBOT=http://127.0.0.1:3000
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw
GID=433850751

echo "=== 确认服务稳定 ==="
for i in $(seq 1 10); do
  st=$(systemctl is-active qq-bridge.service)
  sub=$(systemctl show qq-bridge.service -p SubState --value)
  echo "  [$i] $st/$sub"
  [ "$st" = "active" ] && [ "$sub" = "running" ] && break
  sleep 5
done
sleep 10

echo
echo "=== 发送测试 ==="
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "$ONEBOT/send_group_msg" \
  -d '{"group_id":433850751,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 罗摩形态怎么解锁？"}}]}' \
  | head -c 120
echo

echo
echo "=== 观察 200s（每 40s 打印进度）==="
for i in 1 2 3 4 5; do
  sleep 40
  echo "  --- t=${i}0s ---"
  journalctl -u hades-kb --since "-4min" --no-pager 2>/dev/null | tail -3 || true
  journalctl -u qq-bridge --since "-4min" --no-pager 2>/dev/null | grep -cE "工具统一发送" | sed 's/^/  发送次数: /'
done

echo
echo "=== 最终回复 ==="
curl -s --max-time 25 -H "Authorization: Bearer $TOK" \
  "$ONEBOT/get_group_msg_history?group_id=$GID&count=12" > /tmp/r2.json
python3 - <<'PY'
import json, time
d = json.load(open('/tmp/r2.json', encoding='utf-8'))
found = False
for m in d.get('data', {}).get('messages', []):
    if str(m.get('user_id')) != '3040423776':
        continue
    t = time.strftime('%H:%M:%S', time.localtime(m.get('time', 0)))
    txt = ''.join(s['data'].get('text', '') for s in (m.get('message') or [])
                  if s.get('type') == 'text')
    if txt.strip():
        found = True
        print(f'--- {t} 杜莎 ---')
        print(txt[:900])
if not found:
    print('(未发言)')
PY

echo
echo "=== MCP 调用痕迹（hades-kb 访问日志）==="
journalctl -u hades-kb --since "-5min" --no-pager 2>/dev/null | grep -c "GET /" || echo 0
