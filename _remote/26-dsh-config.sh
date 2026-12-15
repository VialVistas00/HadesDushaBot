#!/usr/bin/env bash
# 步骤 26：配置 DSH 使用端砚 API（OpenAI 兼容）
set -uo pipefail

echo "=== 1. DSH 命令能力 ==="
dsh --help 2>&1 | head -40

echo
echo "=== 2. DSH 配置目录 ==="
ls -la ~/.dsh 2>/dev/null | head -20
echo "--- profiles ---"
ls -la ~/.dsh/profiles 2>/dev/null

echo
echo "=== 3. 现有配置 ==="
cat ~/.dsh/profiles/web/cordis.patch.yml 2>/dev/null | head -40 || echo "(web profile 不存在)"
