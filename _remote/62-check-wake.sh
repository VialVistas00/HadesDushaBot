#!/usr/bin/env bash
# 查看当前每个会话的 wakeConfig（触发器实际值）
set -uo pipefail

CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
echo "=== social-v2 状态文件 ==="
ls -la /root/qq-bridge/state/social-v2.json 2>/dev/null

echo
echo "=== 每个会话的 wakeConfig ==="
python3 - <<'PY'
import json
try:
    d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
except Exception as e:
    print('读取失败:', e); raise SystemExit

sessions = d.get('sessions') or d.get('keys') or {}
if isinstance(sessions, dict):
    for k, v in sessions.items():
        wc = v.get('wakeConfig') or {}
        print(f"\n[{k}]")
        print('  mode   :', wc.get('mode'))
        print('  triggers:', json.dumps(wc.get('triggers'), ensure_ascii=False))
else:
    print('结构:', list(d.keys()))
PY
