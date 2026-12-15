#!/usr/bin/env bash
echo "=== 内存 ==="
free -m | sed -n '1,2p'
echo
echo "=== 服务状态 ==="
for s in hades-kb dsh-web qq-bridge neronet; do
  printf "  %-12s active=%-10s enabled=%s\n" "$s" "$(systemctl is-active $s 2>/dev/null)" "$(systemctl is-enabled $s 2>/dev/null)"
done
echo
echo "=== 内存占用 Top 6 ==="
ps -eo pid,rss,comm --sort=-rss | head -7
echo
echo "=== 监听端口 ==="
ss -tlnp 2>/dev/null | grep -E ':(8137|3080|3000|3001|5100)\b' || echo "  (无相关监听)"
echo
echo "=== 本机到阿里云的连通性基线 ==="
echo -n "  外网出口 IP: "
timeout 8 curl -s --max-time 6 https://api.ipify.org 2>/dev/null || echo "(取不到)"
