#!/usr/bin/env bash
# 步骤 95：把同样的修改应用到 qq-chat-v2
set -uo pipefail
F=/root/qq-bridge/dsh/agent-presets/qq-chat-v2/agent.cordis.yml

echo "=== 1. v2 里的联网指令 ==="
grep -n "web_search\|web_fetch\|moegirl\|多走几步" $F | cut -c1-100

cp $F $F.bak-$(date +%Y%m%d-%H%M%S)

echo
echo "=== 2. 替换 ==="
python3 - <<'PY'
p = '/root/qq-bridge/dsh/agent-presets/qq-chat-v2/agent.cordis.yml'
lines = open(p, encoding='utf-8').read().split('\n')
out = []
removed = 0
inserted = False
NOTICE = ('      - 【本机没有联网能力】这台服务器访问不到 Google / DuckDuckGo / Bing 等搜索服务，'
          'web_search 与 web_fetch 已关闭、调用也会失败。**不要尝试联网搜索，也不要围绕“搜不到”反复重试。**'
          '遇到你不确定的事实性问题，就用一两句话老实说“这个我记不准”，或者反问一句澄清，然后自然结束发言。'
          '不要因为拿不准就反复思考、反复试工具——直接给出你现有的判断，说人话，短一点。')

for ln in lines:
    stripped = ln.strip()
    is_item = stripped.startswith('- ')
    if is_item and ('mcp__web-search-safe' in ln or 'moegirl' in ln or '多走几步' in ln
                    or 'web_search' in ln or 'web_fetch' in ln):
        removed += 1
        if not inserted:
            out.append(NOTICE)
            inserted = True
        continue
    out.append(ln)

open(p, 'w', encoding='utf-8').write('\n'.join(out))
print(f'  删除 {removed} 行，插入声明: {inserted}')
PY

echo
echo "=== 3. YAML 校验 ==="
node -e "
const yaml=require('/root/qq-bridge/node_modules/js-yaml');
try{ yaml.load(require('fs').readFileSync('$F','utf8')); console.log('YAML OK'); }
catch(e){ console.log('错误:', e.message.split('\n')[0]); process.exit(1); }
"

echo
echo "=== 4. 重新生成 + 应用 ==="
cd /root/qq-bridge
node scripts/build-agent-preset-patches.mjs 2>&1 | tail -3
DSH_HOME=/root/.dsh node scripts/setup-dsh.mjs web 2>&1 | grep -E "plugin.*install|检查通过" | head -3

echo
echo "=== 5. 验证两个预设 ==="
for f in qq-chat qq-chat-v2; do
  n=$(grep -c "本机没有联网能力" /root/qq-bridge/plugins/qq-agent-presets/presets/$f.patch.yml 2>/dev/null || echo 0)
  m=$(grep -c "多走几步" /root/qq-bridge/plugins/qq-agent-presets/presets/$f.patch.yml 2>/dev/null || echo 0)
  echo "  $f: 联网声明=$n  残留联网指令=$m"
done
