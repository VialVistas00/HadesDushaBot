#!/usr/bin/env bash
# 关闭错误弹窗 → 勾选自动登录 → 重新生成二维码
set -uo pipefail
export DISPLAY=:99

echo "=== 1. 点「确认」关闭错误弹窗 ==="
# 弹窗「确认」按钮在屏幕约 (763, 468)
xdotool mousemove 763 468
sleep 0.3
xdotool click 1
sleep 2

echo
echo "=== 2. 定位主窗口 ==="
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
echo "=== 3. 截图看当前状态 ==="
import -window root /home/qqbot/shots/step1.png 2>/dev/null

echo
echo "=== 4. 勾「自动登录」 ==="
xdotool mousemove $((BX + 166)) $((BY + 416))
sleep 0.3
xdotool click 1
sleep 1

echo
echo "=== 5. 截图看勾选结果 ==="
import -window root /home/qqbot/shots/step2.png 2>/dev/null

echo
echo "=== 6. 点「刷新」 ==="
xdotool mousemove $((BX + 160)) $((BY + 282))
sleep 0.3
xdotool click 1
sleep 5

echo
echo "=== 7. 最终截图 ==="
import -window root /home/qqbot/shots/qq-qr4.png 2>/dev/null
ls -l /home/qqbot/shots/qq-qr4.png
