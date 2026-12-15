#!/usr/bin/env bash
# 步骤 91：改写预设人格里的联网段落
set -uo pipefail

F=/root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml
ls -l $F 2>/dev/null || { echo "文件不存在，查找中..."; find /root/qq-bridge/dsh -name "*.yml" | head; exit 1; }

cp $F $F.bak-$(date +%Y%m%d-%H%M%S)

echo "=== 1. 原始里的联网指令（定位）==="
grep -n "web_search\|web_fetch\|moegirl\|多走几步" $F | head -10 | cut -c1-160

echo
echo "=== 2. 替换为「不可联网」声明 ==="
python3 - <<'PY'
import re
p = '/root/qq-bridge/dsh/agent-presets/qq-chat/agent.cordis.yml'
s = open(p, encoding='utf-8').read()

old_starts = [
    ' - 遇到需要实时信息、当前日期/节日、新闻、网络用语/梗、或你自己不确定的事实性问题时，主动使用 mcp__web-search-safe__web_search 搜索',
    ' - 当群友直接发来一个 URL 并问你',
    ' - 抓萌娘百科',
    ' - 需要搜索时允许你多走几步',
]

new_text = (' - 【本机没有联网能力】这台服务器访问不到 Google / DuckDuckGo / Bing 等搜索服务，'
            'web_search 与 web_fetch 已关闭、调用也会失败。'
            '**不要尝试联网搜索，也不要围绕“搜不到”反复重试。**'
            '遇到你不确定的事实性问题，就用一两句话老实说“这个我记不准”，或者反问一句澄清，然后自然结束发言。'
            '不要因为拿不准就反复思考、反复试工具——直接给出你现有的判断，说人话，短一点。')

# 找出并删除这些段落（它们在 persona prefix 一整段里，用 - 开头）
changed = 0
for marker in old_starts:
    idx = s.find(marker)
    if idx == -1:
        print(f'  未找到: {marker[:30]}...')
        continue
    # 找到该条目的结尾：下一个 " - " 或换行+缩进结束
    end = s.find('\n', idx)
    while end != -1 and end + 1 < len(s) and s[end+1:end+3] in (' -', '  '):
        nxt = s.find('\n', end + 1)
        if nxt == -1: break
        end = nxt
    s = s[:idx] + s[end+1:]
    changed += 1

if changed:
    # 把新声明插到「QQ 场景规则」末尾（- 群聊里带「引用/回复」之后）
    anchor = '- 群聊里带「引用/回复」的消息'
    ai = s.find(anchor)
    if ai != -1:
        le = s.find('\n', ai)
        s = s[:le+1] + new_text + '\n' + s[le+1:]
        print(f'  已删除 {changed} 段联网指令，并插入「不可联网」声明')
    else:
        print(f'  已删除 {changed} 段，但没找到插入锚点')
else:
    print('  没有可替换的段落')

open(p, 'w', encoding='utf-8').write(s)
PY

echo
echo "=== 3. 验证 ==="
grep -c "本机没有联网能力" $F
grep -n "web_search" $F | head -3 | cut -c1-100 || echo "  已无 web_search 指令"
