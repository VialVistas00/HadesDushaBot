#!/usr/bin/env bash
# 步骤 21：把 qq-bridge 切到适配器要求的 v0.2.2-rc1 (5fe6d3e) 再应用适配器
set -uo pipefail

BRIDGE=/home/qqbot/qq-bridge
TARGET_COMMIT=5fe6d3e1aee014a34047103edfc8aaafc8322176

echo "=== 1. 检查本地 git 仓库 ==="
if [ -d "$BRIDGE/.git" ]; then
  echo "有 .git"
  cd "$BRIDGE"
  git log --oneline -1 2>/dev/null
else
  echo "无 .git（打包时排除了），需要重新获取指定 commit"
fi

echo
echo "=== 2. 从 GitHub 拉取指定 commit（服务器不通 GitHub 时走 codeload）==="
if [ ! -d "$BRIDGE/.git" ]; then
  cd /tmp
  rm -rf qqbridge-target qqbridge-target.tar.gz
  # 试 codeload（不依赖 api.github.com）
  if curl -fsSL --max-time 120 -o /tmp/qqbridge-target.tar.gz \
      "https://codeload.github.com/Derpyu520/qq-bridge/tar.gz/${TARGET_COMMIT}" 2>/dev/null; then
    echo "codeload 下载成功"
    ls -lh /tmp/qqbridge-target.tar.gz
    mkdir -p /tmp/qqbridge-target
    tar -xzf /tmp/qqbridge-target.tar.gz -C /tmp/qqbridge-target --strip-components=1
    rm -rf "$BRIDGE"
    mv /tmp/qqbridge-target "$BRIDGE"
    chown -R qqbot:qqbot "$BRIDGE"
    echo "已替换为目标 commit 源码"
  else
    echo "!!! 服务器无法访问 codeload，需要从本机上传指定 commit 的源码"
    exit 2
  fi
fi

echo
echo "=== 3. 校验关键文件哈希 ==="
cd "$BRIDGE"
sha256sum package-lock.json package.json config.example.json 2>/dev/null
echo "期望 package-lock upstream: 1b19df3e4d0b25bf87cccc3dda6fc0981ac47fd053720698bf1c1d1dbde51086"

echo
echo "=== 4. 应用适配器 ==="
cd /home/qqbot/NeroNet
./node integrations/qq-bridge/adapter/apply-adapter.mjs "$BRIDGE" 2>&1 | tail -30
chown -R qqbot:qqbot "$BRIDGE"
