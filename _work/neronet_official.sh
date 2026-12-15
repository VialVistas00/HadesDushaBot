#!/usr/bin/env bash
set -uo pipefail
echo "=== 用 NeroNet 自带脚本重新接入 ==="
systemctl stop qq-bridge.service 2>/dev/null || true
systemctl stop neronet.service 2>/dev/null || true
sleep 3

cd /home/qqbot/NeroNet
echo "  --- stop.sh ---"
sudo -u qqbot bash ./stop.sh 2>&1 | tail -5 || bash ./stop.sh 2>&1 | tail -5
sleep 5

echo "  --- start.sh ---"
sudo -u qqbot bash ./start.sh 2>&1 | tail -10 || bash ./start.sh 2>&1 | tail -10

echo
echo "=== 等待 ready ==="
for i in $(seq 1 30); do
  R=$(curl -s --max-time 5 http://127.0.0.1:5100/status 2>/dev/null)
  if echo "$R" | grep -q '"ready":true'; then echo "  ready ($i)"; echo "$R"; break; fi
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
