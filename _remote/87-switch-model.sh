#!/usr/bin/env bash
# 步骤 87：全量切换到 Sage-S2.1-Flash
set -uo pipefail

echo "=== 1. 备份 ==="
cp /root/qq-bridge/config.json /root/qq-bridge/config.json.bak-$(date +%Y%m%d-%H%M%S)
cp /root/.dsh/profiles/web/cordis.patch.yml /root/.dsh/profiles/web/cordis.patch.yml.bak-$(date +%Y%m%d-%H%M%S)

echo
echo "=== 2. qq-bridge 换模型 + 加大 maxTokens ==="
python3 - <<'PY'
import json
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))
c['dsh']['model'] = 'Sage-S2.1-Flash'
c['dsh']['reasoningEffort'] = 'off'
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('dsh.model ->', c['dsh']['model'])
PY

echo
echo "=== 3. DSH 默认模型也切过去 ==="
python3 - <<'PY'
for prof in ('web', 'headless'):
    p = f'/root/.dsh/profiles/{prof}/cordis.patch.yml'
    s = open(p, encoding='utf-8').read()
    s = s.replace('    model: deepseek-v4.1-flash-1017', '    model: Sage-S2.1-Flash')
    open(p, 'w', encoding='utf-8').write(s)
    print(f'{prof}: agent-default-model.model -> Sage-S2.1-Flash')
PY

echo
echo "=== 4. 验证 ==="
dsh web --dump-config 2>&1 | grep -A3 'id: agent-default-model' | head -5

echo
echo "=== 5. 重启 ==="
systemctl restart dsh-web
sleep 28
systemctl restart qq-bridge
sleep 20

for s in dsh-web qq-bridge; do printf '  %-12s %s\n' "$s" "$(systemctl is-active $s)"; done
echo
journalctl -u qq-bridge --no-pager -n 6 | sed 's/.*bridge\] /  /' | tail -6
