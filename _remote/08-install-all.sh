#!/usr/bin/env bash
# 步骤 8：安装 Linux QQ + 创建专用运行用户 + 部署 NeroNet
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "=== 1. 安装 QQ (3.2.35 amd64) ==="
if [ ! -f /tmp/qqdl/qq.deb ]; then
  mv /tmp/qqdl/qq.deb.part /tmp/qqdl/qq.deb
fi
apt-get install -y -qq /tmp/qqdl/qq.deb 2>&1 | tail -6
echo "--- QQ 安装结果 ---"
ls -l /opt/QQ/qq 2>/dev/null || { echo "!!! /opt/QQ/qq 缺失"; exit 1; }
/opt/QQ/qq --version 2>/dev/null || true

echo
echo "=== 2. 创建专用运行用户 qqbot ==="
if id qqbot >/dev/null 2>&1; then
  echo "用户 qqbot 已存在"
else
  useradd -m -s /bin/bash qqbot
  echo "已创建用户 qqbot"
fi
id qqbot

echo
echo "=== 3. 部署 NeroNet ==="
INSTALL_DIR=/home/qqbot/NeroNet
if [ -d "$INSTALL_DIR" ]; then
  echo "NeroNet 目录已存在，跳过解压"
else
  mkdir -p "$INSTALL_DIR"
  tar -xzf /tmp/neronet.tar.gz -C "$INSTALL_DIR" --strip-components=1
fi
chown -R qqbot:qqbot "$INSTALL_DIR"
ls -l "$INSTALL_DIR" | head -15

echo
echo "=== 4. 校验包完整性 ==="
cd "$INSTALL_DIR"
if [ -f SHA256SUMS.txt ]; then
  # 用自带清单校验（忽略 self-test 脚本的差异，只看关键文件）
  sha256sum -c SHA256SUMS.txt 2>&1 | grep -E "neronet_|app/index|FAILED" | head -10 || true
fi

echo
echo "=== 5. 中文字体确认 ==="
fc-list 2>/dev/null | grep -ci "noto.*cjk" || echo "0 (可能需要字体)"
