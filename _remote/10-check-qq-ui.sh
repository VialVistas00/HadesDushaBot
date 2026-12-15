#!/usr/bin/env bash
# 步骤 10：截图 QQ 登录界面 + 查看 NeroNet 状态
set -uo pipefail

echo "=== 安装截图工具 ==="
command -v import >/dev/null 2>&1 || apt-get install -y -qq imagemagick >/dev/null 2>&1
command -v xdotool >/dev/null 2>&1 || apt-get install -y -qq xdotool >/dev/null 2>&1

echo "=== NeroNet 启动日志 ==="
tail -25 /tmp/neronet-start.log 2>/dev/null

echo
echo "=== 状态页 ==="
curl -s --max-time 10 http://127.0.0.1:5100/status | head -c 1500
echo

echo
echo "=== X 窗口列表 ==="
DISPLAY=:99 xdotool search --name "." getwindowname %@ 2>/dev/null | head -20
echo "--- 窗口几何 ---"
DISPLAY=:99 xdotool search --name "QQ" 2>/dev/null | while read w; do
  echo "win=$w name=$(DISPLAY=:99 xdotool getwindowname $w 2>/dev/null)"
  DISPLAY=:99 xdotool getwindowgeometry $w 2>/dev/null
done

echo
echo "=== 截取整个屏幕 ==="
mkdir -p /home/qqbot/shots
DISPLAY=:99 import -window root /home/qqbot/shots/qq-login.png 2>/dev/null
ls -l /home/qqbot/shots/qq-login.png
chown -R qqbot:qqbot /home/qqbot/shots
