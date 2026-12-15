#!/usr/bin/env bash
# 步骤 92：按行号精确删除剩余的联网指令
set -uo pipefail
F=/root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml

echo "=== 当前 38-48 行 ==="
sed -n '38,48p' $F | cut -c1-110

echo
echo "=== 删除含 web_fetch / moegirl / 多走几步 的行 ==="
python3 - <<'PY'
p = '/root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml'
lines = open(p, encoding='utf-8').read().split('\n')
out = []
removed = 0
for ln in lines:
    if ('mcp__web-search-safe' in ln) and ('#' not in ln[:ln.find('mcp__web-search-safe')] if 'mcp__web-search-safe' in ln else True):
        # 注释行（第7行）保留，只删 persona 里的条目行
        if ln.strip().startswith('-') or ln.strip().startswith('·'):
            removed += 1
            continue
    if 'moegirl' in ln and ln.strip().startswith('-'):
        removed += 1; continue
    if '多走几步' in ln and ln.strip().startswith('-'):
        removed += 1; continue
    out.append(ln)
open(p, 'w', encoding='utf-8').write('\n'.join(out))
print(f'  删除 {removed} 行')
PY

echo
echo "=== 复查 ==="
grep -n "web_search\|web_fetch\|moegirl" $F | cut -c1-110
echo "--- 联网声明 ---"
grep -n "本机没有联网能力" $F | cut -c1-130

echo
echo "=== 重新生成预设 patch ==="
cd /root/qq-bridge
node scripts/build-agent-preset-patches.mjs 2>&1 | tail -5
echo "--- 应用 ---"
DSH_HOME=/root/.dsh node scripts/setup-dsh.mjs web 2>&1 | grep -E "preset patch|plugin.*install|检查通过" | head -5
