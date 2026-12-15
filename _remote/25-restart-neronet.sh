#!/usr/bin/env bash
# 步骤 25：重启 NeroNet 让动作配置生效
set -uo pipefail

echo "=== 1. 停止 NeroNet（QQ 保持运行）==="
su - qqbot -c "cd /home/qqbot/NeroNet && DISPLAY=:99 ./stop.sh" 2>&1 | tail -5
sleep 5

echo
echo "=== 2. 确认进程 ==="
pgrep -af "neronet" | head -5 || echo "NeroNet 已停止"

echo
echo "=== 3. 重新启动 ==="
su - qqbot -c "cd /home/qqbot/NeroNet && DISPLAY=:99 nohup ./start.sh --wait 90 > /tmp/neronet-restart.log 2>&1 &"
sleep 35

echo
echo "=== 4. 启动日志 ==="
tail -15 /tmp/neronet-restart.log 2>/dev/null

echo
echo "=== 5. 状态 ==="
curl -s --max-time 10 http://127.0.0.1:5100/status

echo
echo
echo "=== 6. OneBot 复测 ==="
TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')
curl -s --max-time 10 -X POST http://127.0.0.1:3000/get_login_info -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}'
echo
echo "=== 7. 动作档案生效检查（调用 get_friend_list）==="
curl -s --max-time 15 -X POST http://127.0.0.1:3000/get_friend_list -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}' | head -c 600
