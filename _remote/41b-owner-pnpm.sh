#!/usr/bin/env bash
# 步骤 41b：装 pnpm + 完成 dsh plugin install + 写入 ownerQQ
set -uo pipefail

echo "=== 1. 安装 pnpm ==="
if command -v pnpm >/dev/null 2>&1; then
  pnpm --version
else
  npm i -g pnpm --registry https://registry.npmmirror.com 2>&1 | tail -3
  which pnpm && pnpm --version
fi

echo
echo "=== 2. 写入 ownerQQ = 2733450423（并放开其私聊）==="
python3 - <<'PY'
import json, shutil, time
p = '/home/qqbot/qq-bridge/config.json'
shutil.copy(p, p + '.bak-' + time.strftime('%Y%m%d-%H%M%S'))
c = json.load(open(p, encoding='utf-8'))
c['ownerQQ'] = 2733450423
c['allow']['private'] = [2733450423]
c['allow']['groups'] = [958971920]
c['allowAllWhenEmpty'] = False
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('ownerQQ =', c['ownerQQ'])
print('allow.private =', c['allow']['private'])
print('allow.groups =', c['allow']['groups'])
PY

echo
echo "=== 3. 重新执行 setup-dsh.mjs（带 pnpm）==="
cd /home/qqbot/qq-bridge
export PATH="/usr/bin:/usr/local/bin:$PATH"
DSH_HOME=/root/.dsh node scripts/setup-dsh.mjs web 2>&1 | tail -18

echo
echo "=== 4. 核对 bundle 能否解析 ==="
dsh web --dump-config 2>&1 | grep -iE "cannot resolve|error" | head -5 || echo "无解析错误"
echo "entry 数量: $(dsh web --dump-config 2>&1 | grep -cE '^- id:')"
echo "--- qq preset 条目 ---"
dsh web --dump-config 2>&1 | grep -iE 'qq-chat|agent-preset' | head -6
