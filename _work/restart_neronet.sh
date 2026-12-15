#!/usr/bin/env bash
set -uo pipefail
echo "=== 重启 neronet（恢复消息推送）==="
systemctl restart neronet.service
sleep 25

echo "=== 状态 ==="
systemctl is-active neronet.service
curl -s --max-time 15 "http://127.0.0.1:5100/status"
echo

echo
echo "=== 同时重启桥接（重连 ws）==="
systemctl restart qq-bridge.service
for i in $(seq 1 30); do
  st=$(systemctl is-active qq-bridge.service 2>/dev/null)
  sub=$(systemctl show qq-bridge.service -p SubState --value 2>/dev/null)
  if [ "$st" = "active" ] && [ "$sub" = "running" ]; then echo "  bridge running ($i)"; break; fi
  sleep 8
done

sleep 20
echo
echo "=== 桥接日志 ==="
journalctl -u qq-bridge --since "-2min" --no-pager 2>/dev/null | tail -12
