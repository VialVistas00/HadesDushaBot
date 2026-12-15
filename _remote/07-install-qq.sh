#!/usr/bin/env bash
# 步骤 7：安装 Linux QQ (amd64) + Xvfb + x11vnc + ffmpeg
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "=== 1. 安装图形与运行依赖 ==="
apt-get update -qq
apt-get install -y -qq \
  xvfb x11vnc ffmpeg \
  libasound2t64 libgbm1 libnss3 libxss1 libxtst6 libgtk-3-0t64 \
  libnotify4 libsecret-1-0 libdrm2 libxkbcommon0 libxcomposite1 \
  libxdamage1 libxrandr2 libatk1.0-0t64 libatk-bridge2.0-0t64 \
  libcups2t64 libpango-1.0-0 libcairo2 fonts-noto-cjk \
  ca-certificates curl procps 2>&1 | tail -5

echo "=== 2. 依赖检查 ==="
for c in Xvfb x11vnc ffmpeg; do echo -n "$c: "; command -v $c || echo MISSING; done

echo "=== 3. 下载 Linux QQ ==="
QQ_URL="https://dldir1v6.qq.com/qqfile/qq/QQNT/Linux/QQ_3.2.18_250626_amd64_01.deb"
mkdir -p /tmp/qqdl
if [ ! -f /tmp/qqdl/qq.deb ]; then
  curl -fL --max-time 600 --retry 3 -o /tmp/qqdl/qq.deb "$QQ_URL" || { echo "下载失败"; exit 1; }
fi
ls -lh /tmp/qqdl/qq.deb
file /tmp/qqdl/qq.deb

echo "=== 4. 安装 QQ ==="
apt-get install -y -qq /tmp/qqdl/qq.deb 2>&1 | tail -8

echo "=== 5. 验证 QQ ==="
ls -la /opt/QQ/ 2>/dev/null | head -10
ls -la /opt/QQ/qq 2>/dev/null || echo "!!! /opt/QQ/qq 不存在"
