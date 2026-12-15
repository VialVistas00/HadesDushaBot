#!/usr/bin/env bash
# 步骤 53：诊断 QQ 登录态 + 截图
set -uo pipefail
export DISPLAY=:99

echo "=== 1. 进程 ==="
ps -eo pid,ppid,user,etime,cmd | grep -E "/opt/QQ/qq$|neronet" | grep -v grep | head -6

echo
echo "=== 2. 状态 ==="
curl -s --max-time 8 http://127.0.0.1:5100/status | head -c 300
echo

echo
echo "=== 3. 窗口 ==="
for w in $(xdotool search --name "QQ|qq" 2>/dev/null); do
  name=$(xdotool getwindowname $w 2>/dev/null)
  eval "$(xdotool getwindowgeometry --shell $w 2>/dev/null)"
  [ "$WIDTH" -gt 100 ] && echo "win=$w name='$name' ${X},${Y} ${WIDTH}x${HEIGHT}"
done

echo
echo "=== 4. 截图 ==="
import -window root /home/qqbot/shots/login-now.png 2>/dev/null
ls -l /home/qqbot/shots/login-now.png

echo
echo "=== 5. 日志 ==="
tail -12 /home/qqbot/NeroNet/data/logs/$(ls -t /home/qqbot/NeroNet/data/logs/ | head -1) 2>/dev/null
