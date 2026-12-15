#!/usr/bin/env bash
# 步骤 43：修复 state 权限 → 启动 bridge
set -uo pipefail

echo "=== 1. 检查归属 ==="
ls -ld /home/qqbot/qq-bridge /home/qqbot/qq-bridge/state 2>/dev/null

echo
echo "=== 2. 修正归属 ==="
chown -R qqbot:qqbot /home/qqbot/qq-bridge
rm -rf /home/qqbot/qq-bridge/state
mkdir -p /home/qqbot/qq-bridge/state
chown qqbot:qqbot /home/qqbot/qq-bridge/state
chmod 700 /home/qqbot/qq-bridge/state
ls -ld /home/qqbot/qq-bridge/state

echo
echo "=== 3. 启动 bridge ==="
su - qqbot -c "cd /home/qqbot/qq-bridge && PATH=/usr/bin:/usr/local/bin:\$PATH setsid nohup /home/qqbot/NeroNet/node src/bridge.js > /tmp/bridge.log 2>&1 &"
sleep 25

echo
echo "=== 4. 状态 ==="
ss -lntp 2>/dev/null | grep 3100 || echo "3100 未监听"
echo "--- 日志 ---"
tail -30 /tmp/bridge.log 2>/dev/null
