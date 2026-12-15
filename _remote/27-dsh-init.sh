#!/usr/bin/env bash
# 步骤 27：初始化 DSH web profile 并写入端砚 provider 配置
set -uo pipefail

echo "=== 1. 首次启动 DSH，生成 profile 骨架 ==="
cat > /tmp/dsh-init.sh <<'INNER'
#!/bin/bash
export DEEPSEEK_API_KEY=REDACTED_PLACEHOLDER
timeout 60 dsh web --help > /tmp/dsh-init.log 2>&1
echo "EXIT=$?" >> /tmp/dsh-init.log
INNER
chmod +x /tmp/dsh-init.sh
/tmp/dsh-init.sh
tail -20 /tmp/dsh-init.log

echo
echo "=== 2. profile 目录 ==="
ls -la ~/.dsh/profiles/web 2>/dev/null || find ~/.dsh -maxdepth 3 -type d 2>/dev/null | head -15
