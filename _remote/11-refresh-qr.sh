#!/usr/bin/env bash
# 步骤 11：刷新二维码 + 启动 x11vnc（仅监听本机）
set -uo pipefail

export DISPLAY=:99

echo "=== 1. 刷新登录二维码 ==="
WIN=$(xdotool search --name "^QQ$" | head -1)
echo "QQ 窗口: $WIN"
xdotool windowactivate "$WIN" 2>/dev/null || true
sleep 1

# 「刷新」按钮大致位置：窗口 2097155 在 (523,195) 320x460，刷新按钮在窗口内约 (157, 282)
# 换算到屏幕坐标: x=523+157=680, y=195+282=477
xdotool mousemove 680 477 click 1
sleep 3

echo "=== 2. 截图确认二维码 ==="
import -window root /home/qqbot/shots/qq-qr.png 2>/dev/null
ls -l /home/qqbot/shots/qq-qr.png

echo
echo "=== 3. 启动 x11vnc（只监听 127.0.0.1:5900）==="
if pgrep -f "x11vnc.*:99" >/dev/null 2>&1; then
  echo "x11vnc 已在运行"
else
  su - qqbot -c "nohup x11vnc -display :99 -localhost -rfbport 5900 -forever -shared -nopw -quiet > /tmp/x11vnc.log 2>&1 &"
  sleep 3
fi
pgrep -af x11vnc | head -3
ss -lntp 2>/dev/null | grep 5900 || echo "!!! 5900 未监听"
