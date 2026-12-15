#!/usr/bin/env bash
set -uo pipefail
echo "=== 用正确环境重启 NeroNet ==="
systemctl stop qq-bridge.service 2>/dev/null || true
systemctl stop neronet.service 2>/dev/null || true
sleep 3
pkill -f "/opt/QQ/qq" 2>/dev/null || true
sleep 4

cd /home/qqbot/NeroNet
export DISPLAY=:99
export HOME=/home/qqbot
echo "  DISPLAY=$DISPLAY"

echo "  --- start.sh (as qqbot) ---"
sudo -u qqbot env DISPLAY=:99 HOME=/home/qqbot bash ./start.sh 2>&1 | tail -12

echo
echo "=== 等待 ready（最多 150s）==="
for i in $(seq 1 30); do
  R=$(curl -s --max-time 5 http://127.0.0.1:5100/status 2>/dev/null)
  if echo "$R" | grep -q '"ready":true'; then echo "  ready ($i)"; echo "  $R"; break; fi
  sleep 5
done

echo
echo "=== 启动桥接 ==="
systemctl start qq-bridge.service
for i in $(seq 1 30); do
  st=$(systemctl is-active qq-bridge.service 2>/dev/null)
  sub=$(systemctl show qq-bridge.service -p SubState --value 2>/dev/null)
  if [ "$st" = "active" ] && [ "$sub" = "running" ]; then echo "  running ($i)"; break; fi
  sleep 8
done
sleep 15
echo
echo "=== 桥接日志 ==="
journalctl -u qq-bridge --since "-3min" --no-pager 2>/dev/null | tail -8
