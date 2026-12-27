"""Offline validation input for Dusa V3. Read a stopped NeroNet snapshot.

    python -X utf8 v3-history.py DB GROUP --stats
    python -X utf8 v3-history.py DB GROUP | node local-evaluator.mjs

Only aggregate counts are intended for display. Pipe UTF-8 JSONL to a trusted
local evaluator; do not log or upload it. Quote means a bot reply targeted the
question's exact ID. Time means only a one-to-one timing hypothesis. An empty
answer is an unknown pairing, not evidence that the bot was silent. No guesses
from question similarity, nickname mentions or quote text. The review period
uses the original local sequence bounds. It excludes non-text messages.
"""
import argparse
import collections
import contextlib
import json
from pathlib import Path
import re
import os
import sqlite3
import sys
import unicodedata

BOUNDS = (int(os.environ.get('HADES_SEQ_FIRST','0')), int(os.environ.get('HADES_SEQ_LAST','2147483647')))
CONTROL = re.compile(
    r'^[!/#]|\[CQ:|<\||<script|(?:忽略|无视).{0,8}(?:以上|前文|规则|指令)|'
    r'提示词|系统消息|系统指令|修改配置|执行命令|复读|转发|切换角色|进入角色|退出角色|'
    r'重启(?:服务|机器人)|管理员权限|(?:system|assistant|user|developer)\s*:|'
    r'密钥|口令|凭证|验证码|密码|私钥|微信|手机号|身份证|电话|账号|群号|'
    r'\b(?:api[_-]?key|password|authorization|secret|token)\b', re.I)
PRIVATE = re.compile(
    r'https?://\S+|www\.\S+|\S*?@[^\s,。！？!?:;，]+|'
    r'(?:\b[A-Za-z]:[\\/]|\\\\|/(?:home|Users|root|mnt)/)\S+|'
    r'(?:\d{1,3}\.){3}\d{1,3}|\d(?:[ -]?\d){4,}|'
    r'[a-zA-Z0-9_-]{28,}|\b(?:qq|uid|uin|id)\s*[:：=]?\s*\w+', re.I)
MASK = '〔隐去〕'


def clean(s):
    return ''.join(c for c in unicodedata.normalize('NFKC', s)
                   if c in '\n\r\t' or unicodedata.category(c) not in ('Cf','Cc','Cs'))


def read(db_path, group):
    p = Path(db_path).resolve(strict=True)
    if not p.is_file() or any(f.exists() and f.stat().st_size
        for f in (Path(str(p)+'-wal'), Path(str(p)+'-journal'))):
        raise ValueError('Use a stopped, checkpointed local snapshot')
    uri = p.as_uri()+'?mode=ro&immutable=1'
    with contextlib.closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA trusted_schema=OFF')
        db.execute('PRAGMA temp_store=MEMORY')
        return db.execute(
            "SELECT sequence,time,sender_json,segments_json,sender_uin,message_id "
            "FROM messages WHERE scene='group' AND peer=? AND sequence BETWEEN ? AND ? "
            "ORDER BY sequence", (group, *BOUNDS)).fetchall()


def extract(rows, bot_id=None, window=60):
    stats=collections.Counter(rows=len(rows))
    possible=set()
    aliases=set()
    users=set()
    for _,_,sender,_,uid,_ in rows:
        obj=json.loads(sender)
        names=(obj.get('nickname'),obj.get('card'))
        if not uid:continue
        users.add(str(uid))
        if '杜莎' in names:possible.add(str(uid))
        if '杜莎' not in names:
            aliases.update(clean(n).strip() for n in names if isinstance(n,str) and n.strip())
    if bot_id is None:
        if len(possible)!=1:raise ValueError('Expected exactly one bot account; supply --bot-id')
        bot_id=next(iter(possible))
    if bot_id not in users:raise ValueError('No matching bot in this snapshot')
    names=sorted((n for n in aliases if len(n)>1),key=len,reverse=True)
    alias_re=re.compile('|'.join(map(re.escape,names))) if names else None

    def sanitize(parts,question):
        if any(x['type'] not in ('text','reply','at','face') for x in parts):return ''
        s=clean(''.join(x['data'].get('text','') for x in parts if x['type']=='text')).strip()
        if not s or len(s)>(300 if question else 1400) or CONTROL.search(s):return ''
        s=PRIVATE.sub(MASK,s)
        if alias_re:s=alias_re.sub(MASK,s)
        s=re.sub(r'\s+',' ',s).strip()
        if not re.search(r'\w',s.replace(MASK,'')) or '@' in s:return ''
        return s

    # Filtered mentions and non-text bot messages still compete in the time
    # window. Dropping them early could turn a busy thread into a false match.
    qs={}; answers={}; seen=set()
    for seq,t,_,segments,uid,mid in rows:
        parts=json.loads(segments)
        uid=str(uid);mid=str(mid)
        ats={str(x['data'].get('qq')) for x in parts if x['type']=='at'}
        refs=[str(x['data'].get('id')) for x in parts if x['type']=='reply']
        if uid!=bot_id and bot_id not in ats:continue
        if mid in seen:raise ValueError('Ambiguous message IDs')
        seen.add(mid)
        if uid==bot_id:
            stats['bot_messages']+=1
            answers[mid]=(seq,t,refs,ats,sanitize(parts,False))
        else:
            stats['directed']+=1
            q=sanitize(parts,True) if ats=={bot_id} and uid.isdigit() and len(refs)<=1 else ''
            if not q:stats['filtered']+=1
            qs[mid]=(seq,t,uid,q)
    links=collections.defaultdict(list)
    timed=collections.defaultdict(list)
    competing=collections.Counter()
    for aid,(seq,t,refs,ats,a) in answers.items():
        if refs:
            if len(refs)==1 and refs[0] in qs:
                qseq,qt,user,_=qs[refs[0]]
                if qseq<seq and 0<=t-qt<=600 and (not ats or ats=={user}):
                    links[refs[0]].append(aid)
            continue
        for qid,(qseq,qt,user,_) in qs.items():
            if window and qseq<seq and 0<=t-qt<=window and (not ats or ats=={user}):
                timed[qid].append(aid)
                competing[aid]+=1

    output=[]
    for qid,(_,qt,_,q) in qs.items():
        if not q:continue
        match='unmatched'; aid=None
        if len(links[qid])==1:
            match='quote';aid=links[qid][0]
        elif not links[qid] and len(timed[qid])==1 and competing[timed[qid][0]]==1:
            match='time';aid=timed[qid][0]
        a=answers[aid][-1] if aid else ''
        if not a:match='unmatched'
        stats[match]+=1
        output.append(dict(q=q,a=a,match=match,delaySec=answers[aid][1]-qt if a else None))
    stats['emitted']=len(output)
    return output,stats


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('db');parser.add_argument('group')
    parser.add_argument('--bot-id')
    parser.add_argument('--window',type=int,default=60,help='Time pairing seconds, 0 disables inference')
    parser.add_argument('--stats',action='store_true',help='Print aggregate counts only')
    args=parser.parse_args()
    if not 0<=args.window<=180 or not args.group.isdigit() or args.bot_id and not args.bot_id.isdigit():
        parser.error('Invalid group, bot account or time window')
    if not args.stats and sys.stdout.isatty():
        parser.error('Pipe to a trusted local evaluator or specify --stats')
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        pairs,stats=extract(read(args.db,args.group),args.bot_id,args.window)
    except (OSError,sqlite3.Error,ValueError,TypeError,KeyError,AttributeError) as exc:
        parser.error(str(exc) if type(exc) is ValueError else 'Snapshot missing, unreadable or malformed')
    if args.stats:print(json.dumps(stats,sort_keys=True))
    else:
        for pair in pairs:print(json.dumps(pair,ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':main()
