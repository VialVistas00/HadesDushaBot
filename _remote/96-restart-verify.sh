#!/usr/bin/env bash
# 步骤 96：重启并做真实对话验证
set -uo pipefail
KEY="sk-PLACEHOLDER"

echo "=== 1. 重启 ==="
systemctl restart dsh-web
sleep 26
systemctl restart qq-bridge
sleep 18
systemctl is-active dsh-web qq-bridge | tr '\n' ' '
echo

echo
echo "=== 2. headless 验证（应快速回答、不联网）==="
cat > /tmp/f.sh <<INNER
#!/bin/bash
export DEEPSEEK_API_KEY="$KEY"
cd /root
t0=\$(date +%s)
timeout 150 dsh --profile headless "用一句话回答：关刀怎么解锁" > /tmp/f.log 2>&1
echo "EXIT=\$? 耗时=\$((\$(date +%s)-t0))s" >> /tmp/f.log
INNER
chmod +x /tmp/f.sh
/tmp/f.sh
tail -6 /tmp/f.log

echo
echo "=== 3. 服务状态 ==="
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 8 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('  mode=%s dshReady=%s onebot=%s/%s' % (d.get('mode'),d.get('dshReady'),ob.get('connected'),ob.get('accountOnline')))
"
python3 -c "import json;c=json.load(open('/root/qq-bridge/config.json'));print('  model =',c['dsh']['model']);print('  webSearch =',c['webSearch']['provider'])"
