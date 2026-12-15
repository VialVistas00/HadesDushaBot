#!/usr/bin/env bash
# 探测服务器网络与可用的 OneBot / DSH QQ 桥接包
set -uo pipefail

echo "=== 服务器访问关键站点 ==="
for u in \
  "https://github.com/NapNeko/NapCatQQ" \
  "https://napcat.napneko.icu/" \
  "https://registry.npmmirror.com/" \
  "https://api.intern-ai.org.cn" \
  "https://discovery-api.intern-ai.org.cn/v1/models" ; do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$u")
  echo "$code  $u"
done

echo
echo "=== npm 上的 DSH QQ 桥接候选 ==="
for p in dsh-onebot-qq dsh-qq-link dsh-napcat-bridge dsh-napcat-keeper; do
  v=$(curl -s --max-time 20 "https://registry.npmmirror.com/$p" | node -e "
    let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{
      try{const j=JSON.parse(s);console.log((j['dist-tags']||{}).latest||'-')}catch(e){console.log('ERR')}
    })")
  echo "$p => $v"
done
