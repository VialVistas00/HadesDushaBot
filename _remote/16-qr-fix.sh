#!/usr/bin/env bash
# 修正窗口定位：取真正的 QQ 主窗口（320x460），勾自动登录并刷新二维码
set -uo pipefail
export DISPLAY=:99

echo "=== 1. 列出所有窗口及几何 ==="
for w in $(xdotool search --name "QQ|qq" 2>/dev/null); do
  name=$(xdotool getwindowname $w 2>/dev/null)
  eval "$(xdotool getwindowgeometry --shell $w 2>/dev/null)"
  echo "win=$w name='$name' pos=${X},${Y} size=${WIDTH}x${HEIGHT}"
done

echo
echo "=== 2. 选面积最大的主窗口 ==="
BEST=""; BESTAREA=0
for w in $(xdotool search --name "QQ|qq" 2>/dev/null); do
  eval "$(xdotool getwindowgeometry --shell $w 2>/dev/null)"
  area=$((WIDTH * HEIGHT))
  if [ "$area" -gt "$BESTAREA" ]; then BEST=$w; BESTAREA=$area; BX=$X; BY=$Y; BW=$WIDTH; BH=$HEIGHT; fi
done
echo "主窗口: $BEST  ${BX},${BY} ${BW}x${BH} (area=$BESTAREA)"
[ -n "$BEST" ] || { echo "!!! 无可用窗口"; exit 1; }

xdotool windowactivate "$BEST" 2>/dev/null || true
sleep 1

echo
echo "=== 3. 勾选「自动登录」（窗口内相对坐标 166,565）==="
CX=$((BX + 166)); CY=$((BY + 565))
echo "点击 $CX,$CY"
xdotool mousemove $CX $CY
sleep 0.3
xdotool click 1
sleep 2

echo
echo "=== 4. 截图确认（勾选后）==="
import -window root /home/qqbot/shots/qq-auto.png 2>/dev/null

echo
echo "=== 5. 点「刷新」生成新二维码 ==="
RX=$((BX + 160)); RY=$((BY + 282))
echo "点击 $RX,$RY"
xdotool mousemove $RX $RY
sleep 0.3
xdotool click 1
sleep 5

echo
echo "=== 6. 最终截图 ==="
import -window root /home/qqbot/shots/qq-qr3.png 2>/dev/null
ls -l /home/qqbot/shots/qq-qr3.png

echo
echo "=== 7. NekoNet 状态 ==="
curl -s --max-time 8 http://127.0.0.1:5100/status 2>/dev/null | grep -oE '<h1>[^<]*</h1>|<p class="first">[^<]*</p>' | head -3
