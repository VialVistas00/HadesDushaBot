#!/usr/bin/env bash
# 步骤 2：探测服务器可用的 GitHub 加速通道
set -uo pipefail

URLS=(
  "https://github.com/NapNeko/NapCatQQ/releases"
  "https://raw.githubusercontent.com/NapNeko/NapCat-Installer/main/script/install.sh"
  "https://ghfast.top/https://raw.githubusercontent.com/NapNeko/NapCat-Installer/main/script/install.sh"
  "https://gh-proxy.com/https://raw.githubusercontent.com/NapNeko/NapCat-Installer/main/script/install.sh"
  "https://hub.gitmirror.com/https://raw.githubusercontent.com/NapNeko/NapCat-Installer/main/script/install.sh"
  "https://cdn.jsdelivr.net/gh/NapNeko/NapCat-Installer@main/script/install.sh"
  "https://registry.npmmirror.com/"
  "https://mirrors.tuna.tsinghua.edu.cn/"
)

for u in "${URLS[@]}"; do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 "$u")
  echo "$code  $u"
done
