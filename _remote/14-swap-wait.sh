#!/usr/bin/env bash
# 步骤 13：加 2G swap（1.6G 内存跑 QQ+DSH 偏紧）+ 等待 DSH 安装
set -uo pipefail

echo "=== 1. 创建 2G swap ==="
if swapon --show | grep -q swapfile; then
  echo "swapfile 已存在"
else
  fallocate -l 2G /swapfile 2>/dev/null || dd if=/dev/zero of=/swapfile bs=1M count=2048 status=none
  chmod 600 /swapfile
  mkswap /swapfile >/dev/null 2>&1
  swapon /swapfile
  grep -q "^/swapfile" /etc/fstab || echo "/swapfile none swap sw 0 0" >> /etc/fstab
  echo "已创建 2G swap"
fi
free -m

echo
echo "=== 2. 调低 swappiness（内存够时不要频繁换出）==="
sysctl -w vm.swappiness=20 >/dev/null
grep -q "vm.swappiness" /etc/sysctl.conf || echo "vm.swappiness=20" >> /etc/sysctl.conf

echo
echo "=== 3. 等待 npm 安装 DSH 完成（最多 8 分钟）==="
for i in $(seq 1 48); do
  if ! pgrep -f "npm i -g @deepseek-ai/dsh" >/dev/null 2>&1; then
    echo "npm 已结束（第 ${i}0 秒）"
    break
  fi
  sleep 10
done

echo
echo "=== 4. 检查 dsh ==="
which dsh 2>/dev/null && dsh --version 2>&1 | head -3 || echo "dsh 未找到，需重装"
