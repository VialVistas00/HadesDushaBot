#!/usr/bin/env bash
# 诊断内存与负载
set -uo pipefail

echo "=== 负载 ==="
uptime

echo
echo "=== 内存 TOP 10 ==="
ps aux --sort=-rss | head -11 | awk '{printf "%-8s %6s %6s %5s%% %s\n", $1, $2, int($6/1024)"M", $3, substr($0, index($0,$11), 80)}'

echo
echo "=== qqbot 用户进程内存合计 ==="
ps -u qqbot -o rss= | awk '{s+=$1} END {printf "%.0f MB\n", s/1024}'

echo
echo "=== QQ 进程数 ==="
pgrep -c -u qqbot -f "/opt/QQ/qq" || echo 0

echo
echo "=== swap ==="
free -m

echo
echo "=== NeroNet 状态 ==="
curl -s --max-time 8 http://127.0.0.1:5100/status 2>/dev/null | grep -oE '<h1>[^<]*</h1>|<p class="first">[^<]*</p>' | head -4

echo
echo "=== QQ 登录状态（NeroNet 日志尾）==="
tail -6 /tmp/neronet-start.log 2>/dev/null
