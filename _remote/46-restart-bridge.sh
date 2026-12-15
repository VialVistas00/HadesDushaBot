#!/usr/bin/env bash
# 步骤 46：清理残留 + root 身份重启 bridge
set -uo pipefail

echo "=== 1. 彻底停止所有 bridge ==="
pkill -f "src/bridge.js" 2>/dev/null || true
sleep 3
pgrep -af "bridge.js" || echo "无 bridge 进程"

echo
echo "=== 2. 清理日志与锁 ==="
rm -f /tmp/bridge.log /tmp/bridge.out.log
rm -f /root/qq-bridge/state/bridge.lock
ls -la /root/qq-bridge/state/ 2>/dev/null | head -5

echo
echo "=== 3. 确认 DSH 可用 ==="
ss -lntp 2>/dev/null | grep 3080 && echo "DSH 3080 在监听"
ls -l /root/.dsh/.credentials.yaml

echo
echo "=== 4. 启动 bridge（root）==="
cd /root/qq-bridge
setsid nohup /usr/bin/node src/bridge.js > /root/qq-bridge/state/bridge.log 2>&1 &
NEWPID=$!
echo "bridge PID=$NEWPID"
sleep 20

echo
echo "=== 5. 状态 ==="
pgrep -af "bridge.js" | head -3
ss -lntp 2>/dev/null | grep 3100 || echo "3100 未监听"
echo "--- 日志 ---"
tail -20 /root/qq-bridge/state/bridge.log
