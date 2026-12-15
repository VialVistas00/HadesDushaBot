#!/usr/bin/env bash
# 步骤 20：允许 DSH 必需的安装脚本并重装
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "=== 1. 允许安装脚本 ==="
npm config set allow-scripts=@deepseek-ai/dsh-subprocess-local,koffi,node-pty,@google/genai,protobufjs --location=user
npm config get allow-scripts

echo
echo "=== 2. 重装 DSH（让 postinstall 生效）==="
cat > /tmp/dsh-install2.sh <<'INNER'
#!/bin/bash
echo "START $(date)" > /tmp/dsh-install2.log
npm i -g @deepseek-ai/dsh@0.2.2-rc.5 >> /tmp/dsh-install2.log 2>&1
echo "EXIT_CODE=$?" >> /tmp/dsh-install2.log
echo "DONE $(date)" >> /tmp/dsh-install2.log
INNER
chmod +x /tmp/dsh-install2.sh
setsid nohup /tmp/dsh-install2.sh > /dev/null 2>&1 &
echo "已提交"

echo
echo "=== 3. 同时解压 qq-bridge 源码 ==="
if [ -f /tmp/qqbridge-src.tar.gz.part ]; then
  mv -f /tmp/qqbridge-src.tar.gz.part /tmp/qqbridge-src.tar.gz
fi
rm -rf /home/qqbot/qq-bridge
tar -xzf /tmp/qqbridge-src.tar.gz -C /home/qqbot/
chown -R qqbot:qqbot /home/qqbot/qq-bridge
echo "--- qq-bridge 内容 ---"
ls -l /home/qqbot/qq-bridge | head -12

echo
echo "=== 4. 应用适配器 ==="
cd /home/qqbot/NeroNet
./node integrations/qq-bridge/adapter/apply-adapter.mjs /home/qqbot/qq-bridge 2>&1 | tail -25

echo
echo "=== 5. 适配后结构 ==="
ls -l /home/qqbot/qq-bridge/src 2>/dev/null | head -12
chown -R qqbot:qqbot /home/qqbot/qq-bridge
