#!/usr/bin/env bash
# 步骤 6：检查 QQ 下载源与图形环境依赖
set -uo pipefail

echo "=== 腾讯下载源可用性 ==="
for u in https://im.qq.com/ https://dldir1.qq.com/ https://dldir1v6.qq.com/ ; do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 "$u")
  echo "$code  $u"
done

echo
echo "=== 已装工具 ==="
for c in dpkg apt-get xvfb-run Xvfb x11vnc ffmpeg; do
  p=$(command -v "$c" 2>/dev/null || echo "-")
  echo "$c => $p"
done

echo
echo "=== 系统 ==="
. /etc/os-release
echo "VERSION_ID=$VERSION_ID CODENAME=$VERSION_CODENAME"

echo
echo "=== 现有用户 ==="
getent passwd | awk -F: '$3>=1000 && $3<65000 {print $1" "$3" "$6}'
