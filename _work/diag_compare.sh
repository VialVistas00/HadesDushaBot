#!/usr/bin/env bash
set -uo pipefail
echo "=== 1. 对比：958971920 群能否收到消息事件 ==="
MARK=$(date '+%Y-%m-%d %H:%M:%S')
curl -s --max-time 20 -H "Authorization: Bearer REDACTED_BEARER" \
  -H 'Content-Type: application/json' -X POST "http://127.0.0.1:3000/send_group_msg" \
  -d '{"group_id":958971920,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 测试唤醒"}}]}' | head -c 100
echo
sleep 15
echo "  --- 958971920 在标记后的日志 ---"
journalctl -u qq-bridge --since "$MARK" --no-pager 2>/dev/null | tail -10

echo
echo "=== 2. QQ 用户目录里的群设置（是否免打扰/不接收）==="
find /home/qqbot/.config/QQ -name "*.db" -o -name "*.json" 2>/dev/null | head -10
echo "  --- 查找群设置文件 ---"
ls -la /home/qqbot/.config/QQ/ 2>/dev/null | head -15

echo
echo "=== 3. NeoNet 是否开启了群消息过滤（historySync / 只在被 @ 时推送）==="
python3 -c "
import json
d = json.load(open('/home/qqbot/NeroNet/data/config/onebot_3040423776.json', encoding='utf-8'))
print('  historySync =', d.get('historySync'))
print('  statusCommand =', d.get('statusCommand'))
print('  notifications =', d.get('notifications'))
"
