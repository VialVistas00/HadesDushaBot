#!/usr/bin/env bash
# 步骤 77：生成一条真实的 @ 消息，观察完整链路（含工具调用）
set -uo pipefail

TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')
GROUP=958971920
BASE=$(journalctl -u qq-bridge --no-pager -n 2000 | wc -l)

echo "本机无法伪造「别人发的」消息（OneBot 只能以自己身份发出，会触发 isSelf 被忽略）。"
echo
echo "=== 当前 waitConfig（是否被重置）==="
python3 - <<'PY'
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
for k, c in d.get('conversations', {}).items():
    t = c.get('wakeConfig', {}).get('triggers', {})
    print(f'[{k}] atMention={t.get("atMention")} nameMention={t.get("nameMention")} '
          f'keywords={len(t.get("keywords") or [])} question={t.get("question")} '
          f'poke={t.get("poke")} probability={t.get("probability")}')
PY

echo
echo "=== 硬闸是否在工作：日志里最近的唤醒原因 ==="
journalctl -u qq-bridge --no-pager -n 300 | grep -E "唤醒 group|计划唤醒" | tail -5

echo
echo "=== 最近的忽略记录（白名单生效证据）==="
journalctl -u qq-bridge --no-pager -n 300 | grep "忽略未授权会话" | tail -5 | sed 's/.*bridge\] //'
