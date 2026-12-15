#!/usr/bin/env bash
# 步骤 81：上传管理脚本并测试
set -uo pipefail
mkdir -p /root/qq-bridge/ops
cat > /root/qq-bridge/ops/restrictions.sh <<'SCRIPT'
#!/usr/bin/env bash
# 查看/修改「@ 才回 + 私聊仅管理员」这两条限制
# 用法:
#   ./restrictions.sh show              查看当前状态
#   ./restrictions.sh set-owner <QQ号>  更换管理员
#   ./restrictions.sh add-group <群号>  增加允许的群
#   ./restrictions.sh del-group <群号>  移除允许的群
set -uo pipefail
CFG=/root/qq-bridge/config.json
STATE=/root/qq-bridge/state/social-v2.json

case "${1:-show}" in
  show)
    echo "── 私聊白名单（仅管理员）──"
    python3 -c "
import json
c=json.load(open('$CFG'))
print('  ownerQQ         :', c.get('ownerQQ'))
print('  allow.private   :', c['allow'].get('private'))
print('  allow.groups    :', c['allow'].get('groups'))
print('  allowAllWhenEmpty:', c.get('allowAllWhenEmpty'))
"
    echo
    echo "── 群聊触发器（仅 @）──"
    python3 -c "
import json
d=json.load(open('$STATE'))
for k,v in d.get('conversations',{}).items():
    t=v.get('wakeConfig',{}).get('triggers',{})
    print('  [%s] atMention=%s nameMention=%s keywords=%d question=%s poke=%s probability=%s' % (
      k, t.get('atMention'), t.get('nameMention'), len(t.get('keywords') or []),
      t.get('question'), t.get('poke'), t.get('probability')))
"
    echo
    echo "── 服务 ──"
    for s in xvfb-qq neronet dsh-web qq-bridge; do
      printf '  %-12s %s\n' "$s" "$(systemctl is-active "$s")"
    done
    ;;
  set-owner)
    NEW=${2:?用法: set-owner <QQ号>}
    python3 - "$NEW" <<'PY'
import json, sys
new = int(sys.argv[1])
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))
c['ownerQQ'] = new
c['allow']['private'] = [new]
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('ownerQQ ->', new, ' 私聊白名单 ->', [new])
PY
    systemctl restart qq-bridge && echo "已重启 qq-bridge"
    ;;
  add-group)
    G=${2:?用法: add-group <群号>}
    python3 - "$G" <<'PY'
import json, sys
g = int(sys.argv[1])
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))
gs = c['allow'].setdefault('groups', [])
if g not in gs: gs.append(g)
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('allow.groups ->', gs)
PY
    systemctl restart qq-bridge && echo "已重启（新群继承「仅 @」默认值）"
    ;;
  del-group)
    G=${2:?用法: del-group <群号>}
    python3 - "$G" <<'PY'
import json, sys
g = int(sys.argv[1])
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))
c['allow']['groups'] = [x for x in c['allow'].get('groups', []) if x != g]
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('allow.groups ->', c['allow']['groups'])
PY
    systemctl restart qq-bridge && echo "已重启"
    ;;
  *)
    echo "可用: show | set-owner <QQ> | add-group <群号> | del-group <群号>"
    exit 1
    ;;
esac
SCRIPT
chmod +x /root/qq-bridge/ops/restrictions.sh

echo "=== 测试 show ==="
/root/qq-bridge/ops/restrictions.sh show
