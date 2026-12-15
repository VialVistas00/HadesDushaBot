#!/usr/bin/env bash
set -uo pipefail
ONEBOT=http://127.0.0.1:3000
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw
GID=433850751

echo "=== 重启 dsh-web（重新拉起 MCP）==="
systemctl restart dsh-web.service
for i in $(seq 1 40); do
  curl -sf --max-time 3 http://127.0.0.1:3080/ >/dev/null 2>&1 && { echo "  up"; break; }
  sleep 3
done
python3 -c "import json;json.dump({'sessions':{},'sessionPolicies':{}},open('/root/qq-bridge/state/sessions.json','w'),indent=2)" 2>/dev/null
systemctl restart qq-bridge.service
for i in $(seq 1 30); do
  st=$(systemctl is-active qq-bridge.service 2>/dev/null)
  sub=$(systemctl show qq-bridge.service -p SubState --value 2>/dev/null)
  if [ "$st" = "active" ] && [ "$sub" = "running" ]; then echo "  bridge running"; break; fi
  sleep 8
done

sleep 15
echo
echo "=== 发送测试：贝奥武夫形态（盾的第四形态）==="
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "$ONEBOT/send_group_msg" \
  -d '{"group_id":433850751,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 贝奥武夫形态怎么解锁？"}}]}' \
  | head -c 120
echo

echo
echo "=== 等待 160s ==="
sleep 160

echo
echo "=== 机器人回复 ==="
curl -s --max-time 25 -H "Authorization: Bearer $TOK" \
  "$ONEBOT/get_group_msg_history?group_id=$GID&count=10" > /tmp/r.json
python3 - <<'PY'
import json, time
d = json.load(open('/tmp/r.json', encoding='utf-8'))
for m in d.get('data', {}).get('messages', []):
    if str(m.get('user_id')) != '3040423776':
        continue
    t = time.strftime('%H:%M:%S', time.localtime(m.get('time', 0)))
    txt = ''.join(s['data'].get('text', '') for s in (m.get('message') or [])
                  if s.get('type') == 'text')
    if txt.strip():
        print(f'--- {t} 杜莎 ---')
        print(txt[:900])
PY

echo
echo "=== 内存 ==="
free -m | sed -n 2p
