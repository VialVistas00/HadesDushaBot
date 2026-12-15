#!/usr/bin/env bash
# 步骤 42：启动 DSH Web (3080) + qq-bridge (3100)
set -uo pipefail
KEY="sk-PLACEHOLDER"

echo "=== 1. 启动 DSH Web (127.0.0.1:3080) ==="
pkill -f "dsh --profile web" 2>/dev/null || true
pkill -f "dsh web" 2>/dev/null || true
sleep 2

cat > /tmp/start-dsh.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
export PATH=/usr/bin:/usr/local/bin:\$PATH
cd /root
exec dsh web --port 3080 --host 127.0.0.1 --no-open >> /tmp/dsh-web.log 2>&1
INNER
chmod +x /tmp/start-dsh.sh
setsid nohup /tmp/start-dsh.sh > /dev/null 2>&1 &
echo "DSH 已提交启动"
sleep 30

echo
echo "=== 2. DSH 状态 ==="
ss -lntp 2>/dev/null | grep 3080 || echo "3080 未监听"
tail -20 /tmp/dsh-web.log 2>/dev/null

echo
echo "=== 3. 启动 qq-bridge ==="
cd /home/qqbot/qq-bridge
cat > /tmp/start-bridge.sh <<INNER
#!/bin/bash
cd /home/qqbot/qq-bridge
export PATH=/usr/bin:/usr/local/bin:\$PATH
exec /home/qqbot/NeroNet/node src/bridge.js >> /tmp/bridge.log 2>&1
INNER
chmod +x /tmp/start-bridge.sh
su - qqbot -c "setsid nohup /tmp/start-bridge.sh > /dev/null 2>&1 &"
echo "bridge 已提交启动"
sleep 25

echo
echo "=== 4. bridge 状态 ==="
ss -lntp 2>/dev/null | grep 3100 || echo "3100 未监听"
tail -30 /tmp/bridge.log 2>/dev/null
