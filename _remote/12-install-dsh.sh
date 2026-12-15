#!/usr/bin/env bash
# 步骤 12：安装 DSH Web
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "=== 1. 安装 DSH（0.2.2 线，与 NeroNet 适配器测试版本一致）==="
npm config set registry https://registry.npmmirror.com
npm i -g @deepseek-ai/dsh@0.2.2-rc.5 2>&1 | tail -8

echo
echo "=== 2. 验证 dsh 命令 ==="
which dsh || { echo "!!! dsh 不在 PATH"; ls -l /usr/bin/dsh /usr/local/bin/dsh 2>/dev/null; }
dsh --version 2>&1 | head -3

echo
echo "=== 3. 版本信息 ==="
npm ls -g --depth=0 2>/dev/null | head -10
