#!/usr/bin/env bash
# 刷新二维码（先勾「自动登录」再刷新）
set -uo pipefail
export DISPLAY=:99

echo "=== 1. 定位 QQ 登录窗口 ==="
WIN=$(xdotool search --name "^QQ$" | head -1)
if [ -z "$WIN" ]; then
  echo "!!! 找不到 QQ 窗口，可能已登录或崩溃"
  xdotool search --name "." getwindowname %@ 2>/dev/null | head -10
  exit 1
fi
echo "QQ 窗口: $WIN"
eval "$(xdotool getwindowgeometry --shell $WIN)"
echo "几何: ${X},${Y} ${WIDTH}x${HEIGHT}"

xdotool windowactivate "$WIN" 2>/dev/null || true
sleep 1

echo
echo "=== 2. 勾选「自动登录」 ==="
# 「自动登录」复选框在窗口内约 (166, 565) → 屏幕坐标
CX=$((X + 166)); CY=$((Y + 565))
echo "点击坐标: $CX,$CY"
xdotool mousemove $CX $CY click 1
sleep 1

echo
echo "=== 3. 点「刷新」生成新码 ==="
RX=$((X + 157)); RY=$((Y + 282))
echo "刷新按钮坐标: $RX,$RY"
# 先截一张看当前是否已显示刷新按钮
import -window root /home/qqbot/shots/qq-before.png 2>/dev/null
xdotool mousemove $RX $RY click 1
sleep 4

echo
echo "=== 4. 截图 ==="
import -window root /home/qqbot/shots/qq-qr2.png 2>/dev/null
ls -l /home/qqbot/shots/qq-qr2.png

echo
echo "=== 5. 当前状态 ==="
curl -s --max-time 8 http://127.0.0.1:5100/status 2>/dev/null | grep -oE '<h1>[^<]*</h1>|<p class="first">[^<]*</p>' | head -3
