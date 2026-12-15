#!/usr/bin/env bash
set -uo pipefail
echo "=== 彻底重启 QQ + NeoNet（按依赖顺序）==="
systemctl stop qq-bridge.service
systemctl stop neronet.service
sleep 3
# 重启 QQ 客户端（在 Xvfb 上）
pkill -f "/opt/QQ/qq" 2>/dev/null || true
sleep 5
systemctl restart xvfb-qq.service 2>/dev/null || true
sleep 3
systemctl start neronet.service
echo "  等待 QQ 与 NeoNet 就绪（最多 120s）…"
for i in $(seq 1 24); do
  R=$(curl -s --max-time 5 http://127.0.0.1:5100/status 2>/dev/null)
  if echo "$R" | grep -q '"ready":true'; then echo "  ready ($i)"; break; fi
  sleep 5
done
curl -s --max-time 10 http://127.0.0.1:5100/status
echo

echo
echo "=== 启动桥接 ==="
systemctl start qq-bridge.service
for i in $(seq 1 30); do
  st=$(systemctl is-active qq-bridge.service 2>/dev/null)
  sub=$(systemctl show qq-bridge.service -p SubState --value 2>/dev/null)
  if [ "$st" = "active" ] && [ "$sub" = "running" ]; then echo "  running ($i)"; break; fi
  sleep 8
done

sleep 20
echo
echo "=== 桥接日志 ==="
journalctl -u qq-bridge --since "-3min" --no-pager 2>/dev/null | tail -10
