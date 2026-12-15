#!/usr/bin/env bash
# 步骤 23：诊断 QQ 进程与 NeroNet 状态
set -uo pipefail

echo "=== 1. QQ 进程 ==="
ps -u qqbot -o pid,etime,rss,cmd | grep -E "QQ/qq|neronet" | grep -v grep | head -12

echo
echo "=== 2. NeroNet 状态页原始内容 ==="
curl -s --max-time 10 http://127.0.0.1:5100/status 2>&1 | head -c 2000
echo

echo
echo "=== 3. NeroNet 日志 ==="
tail -20 /tmp/neronet-start.log 2>/dev/null
echo "--- logs 目录 ---"
ls -lt /home/qqbot/NeroNet/data/logs/ 2>/dev/null | head -5
for f in $(ls -t /home/qqbot/NeroNet/data/logs/*.log 2>/dev/null | head -1); do
  echo "--- $f (tail 20) ---"
  tail -20 "$f"
done

echo
echo "=== 4. 窗口状态 ==="
DISPLAY=:99 xdotool search --name "." getwindowname %@ 2>/dev/null | head -10

echo
echo "=== 5. 截图 ==="
DISPLAY=:99 import -window root /home/qqbot/shots/now.png 2>/dev/null
ls -l /home/qqbot/shots/now.png
