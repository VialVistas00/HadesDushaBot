#!/usr/bin/env bash
# 步骤 37：connect-qqbridge 连接 NeroNet 与 qq-bridge
set -uo pipefail

echo "=== 1. 先看 connect-qqbridge 的检查模式 ==="
cd /home/qqbot/NeroNet
./integrations/qq-bridge/connect-qqbridge.sh --bridge /home/qqbot/qq-bridge --check 2>&1 | tail -30

echo
echo "=== 2. 实际执行连接 ==="
./integrations/qq-bridge/connect-qqbridge.sh --bridge /home/qqbot/qq-bridge 2>&1 | tail -30

echo
echo "=== 3. 生成的 bridge 配置关键段 ==="
python3 - <<'PY'
import json
p = '/home/qqbot/qq-bridge/config.json'
try:
    c = json.load(open(p))
    for k in ('dsh', 'onebot', 'snowluma', 'ownerQQ', 'allow', 'consolePort', 'agentPreset'):
        if k in c:
            v = c[k]
            if isinstance(v, dict):
                print(f'{k}:')
                for kk, vv in v.items():
                    s = str(vv)
                    if 'oken' in kk and len(s) > 8:
                        s = s[:6] + '...' + s[-4:]
                    print(f'  {kk}: {s}')
            else:
                print(f'{k}: {v}')
except Exception as e:
    print('读取失败:', e)
PY
