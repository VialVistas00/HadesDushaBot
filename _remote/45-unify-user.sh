#!/usr/bin/env bash
# 步骤 45：统一运行用户 —— 让 bridge 以 root 读 DSH 凭据
set -uo pipefail

echo "=== 1. 停掉 qqbot 的 bridge ==="
pkill -u qqbot -f "src/bridge.js" 2>/dev/null || true
sleep 2
pgrep -af "src/bridge.js" || echo "bridge 已停止"

echo
echo "=== 2. 把 qq-bridge 迁移到 /root/qq-bridge（与 DSH 同用户）==="
if [ -d /root/qq-bridge ]; then
  echo "目标已存在，先备份"
  mv /root/qq-bridge /root/qq-bridge.bak-$(date +%s)
fi
cp -a /home/qqbot/qq-bridge /root/qq-bridge
chown -R root:root /root/qq-bridge
ls -ld /root/qq-bridge
echo "--- 关键配置迁移确认 ---"
python3 -c "
import json
c=json.load(open('/root/qq-bridge/config.json'))
print('ownerQQ      :', c['ownerQQ'])
print('allow.groups :', c['allow']['groups'])
print('allow.private:', c['allow']['private'])
print('onebot.wsUrl :', c['onebot']['wsUrl'])
print('dsh.baseUrl  :', c['dsh']['baseUrl'])
print('dsh.model    :', c['dsh']['model'])
"

echo
echo "=== 3. 重新生成 MCP 路径（指向新位置）==="
cd /root/qq-bridge
DSH_HOME=/root/.dsh node scripts/setup-dsh.mjs web 2>&1 | grep -E "MCP 条目|plugin.*install|检查通过" | head -5

echo
echo "=== 4. 启动 bridge（root，与 DSH 同用户）==="
cd /root/qq-bridge
setsid nohup /usr/bin/node src/bridge.js > /tmp/bridge.log 2>&1 &
sleep 25

echo
echo "=== 5. 状态 ==="
ss -lntp 2>/dev/null | grep 3100 || echo "3100 未监听"
echo "--- 日志 ---"
tail -25 /tmp/bridge.log
