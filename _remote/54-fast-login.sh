#!/usr/bin/env bash
# 步骤 54：快速登录（勾自动登录 → 点登录）
set -uo pipefail
export DISPLAY=:99

echo "=== 1. 定位主窗口 ==="
BEST=""; BESTAREA=0
for w in $(xdotool search --name "QQ|qq" 2>/dev/null); do
  eval "$(xdotool getwindowgeometry --shell $w 2>/dev/null)"
  area=$((WIDTH * HEIGHT))
  if [ "$area" -gt "$BESTAREA" ]; then BEST=$w; BESTAREA=$area; BX=$X; BY=$Y; BW=$WIDTH; BH=$HEIGHT; fi
done
echo "主窗口: $BEST ${BX},${BY} ${BW}x${BH}"
xdotool windowactivate "$BEST" 2>/dev/null || true
sleep 1

echo
echo "=== 2. 勾选「自动登录」（相对 660,463 → 绝对）==="
xdotool mousemove $((BX + 137)) $((BY + 268))
sleep 0.4
xdotool click 1
sleep 1
import -window root /home/qqbot/shots/s1.png 2>/dev/null

echo
echo "=== 3. 点「登录」按钮（相对 683,520 → 绝对）==="
xdotool mousemove $((BX + 160)) $((BY + 325))
sleep 0.4
xdotool click 1
sleep 8

echo
echo "=== 4. 截图 ==="
import -window root /home/qqbot/shots/s2.png 2>/dev/null

echo
echo "=== 5. 状态 ==="
curl -s --max-time 10 http://127.0.0.1:5100/status | grep -oE '\{[^<]*\}' | head -1
echo
echo "--- 日志 ---"
tail -6 /home/qqbot/NeroNet/data/logs/$(ls -t /home/qqbot/NeroNet/data/logs/ | head -1) 2>/dev/null
