"""Select an evidence card after semantic classification. No network access."""
import re,json
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
CARDS=json.loads((ROOT/'cards.json').read_text(encoding='utf8'))
DEFERRED={row['name'] for row in json.loads((ROOT/'dynamic_audit.json').read_text(encoding='utf8')) if row['status']=='deferred'}
def norm(q):
    return re.sub(r'[\s·「」《》？！?！。，,]','',q.lower())
lookup={}
for r in CARDS:
    for n in r['names']:
        lookup.setdefault(norm(n),[]).append(r)

def intent(q):
    if re.search('解锁|怎么让|解开|前置|开启|怎么开|如何开|怎么拿|怎么得|获得|获取|没出|不出|通关|触发|怎么去|怎么上|怎么到|如何去|唤醒|揭示|怎么见|条件|unlock',q):return 'unlock'
    if re.search('花费|几滴|泰坦之血|泰坦血|多少血|材料|消耗|成本|满级|多少钱|升级要|费用',q):return 'cost'
    if re.search('几秒|多久|多少|几次|数值|倍率|基础伤害|稀有度|伤害值|伤害是|各品质',q):return 'number'
    if re.search('机制|效果|有什么用|吸血|扣血|反弹|作用|技能|特性|回复|怎么用|干嘛|加成|招式|惩罚',q):return 'effect'
    if re.search('什么|哪个|是啥|是谁|叫啥|叫什么',q):return 'identity'
    return 'general'

def version(q):
    if re.search('二代|第2代|2代|续作|哈迪斯[二2Ⅱ]|黑帝斯[二2Ⅱ]|hades(ii|2|Ⅱ|ⅱ)|墨利诺',q):return 'hades2'
    if re.search('一代|第1代|1代|初代|哈迪斯[一1Ⅰ]|黑帝斯[一1Ⅰ]|hades(i|1|Ⅰ|ⅰ)|扎格列',q):return 'hades1'
    return ''

def special(q,game):
    def find(kind):
        rows=[r for r in CARDS if r['intent']==kind and (not game or r['game']==game)
              and any(norm(n) in q for n in r['names'])]
        if len(rows)==1:return rows[0]
    if re.search('好感|心锁|锁心|仙酒|蜜露|蜜酒|送礼|送酒|伴偶|玩偶|伙伴|亲密|装修|羁绊|感情|恋爱|锁住|红心|解心|锁怎么|怎么送',q):
        r=find('bond')
        if r:return r
    if game!='hades1' and '地表' in q and re.search('又封|又关|又锁|重新锁|堤丰|提丰|打完.*上不去',q):
        return next(r for r in CARDS if r['intent']=='relock')
    if game!='hades1' and ('解开宿命羁绊' in q or ('冥脉宿命' in q and '有什么效果' not in q) or ('地表' in q and re.search('掉血|扣血|流血|持续伤害|活下来|生存|诅咒|掉生命|减血|存活|暴毙|死得快|一直死',q))):
        return next(r for r in CARDS if r['intent']=='surface')
    if game!='hades1' and re.search('地表|畅通无阻|地面路线|奥林匹斯山',q) and not re.search('首领|打谁|打什么|区域|敌人|武器|boss|剧情|怎么打|多久|多少关',q):
        if re.search('怎么去|如何去|怎样去|咋去|怎么上|怎么走|怎么进|怎么到|如何上|咋上|上地表|去地表|地表门|地表的门|入口|通往|打不开|开门|怎么开|开启|解锁|畅通无阻|材料|路线|进不去|去不了',q):
            return next(r for r in CARDS if r['id']=='WorldUpgradeAltRunDoor' and r['intent']==('cost' if '材料' in q else 'unlock'))
    r=find('weapon')
    if r:
        for key,desc in [('blocked','不能同时选，明确互斥'),('requires','可以，这是该形态的专属联动')]:
            match=[x for x in r[key] if x in q]
            if len(match)==1 and not re.search('专属和互斥|有哪些',q):
                return dict(r,answer=desc+'：'+r['names'][0]+'与「'+match[0]+'」。')
    if r and (re.search('联动|互斥|专属|锤子|锤改|强化|冲突|兼容|不能拿|不能出|排除',q) or any(x in q for x in r['blocked']+r['requires'])):
        return r
    r=find('duo')
    if r and re.search('双重|前置|条件|怎么出|怎么拿|怎么凑|解锁|怎么刷|触发|出不了|不出|需要|想出|算不算|能出|海冲雷双|海雷双',q):
        return r

@lru_cache(maxsize=512)
def retrieve(question):
    q=norm(question)
    game=version(q)
    if any(n in q for n in DEFERRED):return {"answer":"","sources":[]}
    if re.search('补丁|什么时候加入|何时加入|版本加入|作者|首发日期|发布日期',q):return {'answer':'','sources':[]}
    r=special(q,game)
    if r:
        return dict(answer=('【一代】' if r['game']=='hades1' else '【二代】')+r['answer'],sources=r['sources'],intent=r['intent'])
    return ordinary(q,game)

def ordinary(q,game):
    kind=intent(q)
    hits=[k for k in lookup if k in q and (len(k)>2 or not k[-1].isdigit() or not re.search(k+r'\d',q))]
    exact=[k for k in hits if re.fullmatch(r'(一代|二代|哈迪斯[12]?|hadesii|hades2)?'+re.escape(k)+'有什么效果',q)]
    if exact:
        hits=exact
        kind='effect'
    if not hits:return None
    if re.search('补丁|什么时候加入|何时加入|版本加入|作者|首发日期|发布日期',q):return {'answer':'','sources':[]}
    hits=[k for k in hits if not any(k!=other and k in other for other in hits)]
    if any(a not in b and b not in a for i,a in enumerate(hits) for b in hits[i+1:]):
        # Multiple distinct entities cannot be resolved by substring length.
        if not set.intersection(*[{r['id'] for r in lookup[n]} for n in hits]):return None
    longest=max(map(len,hits))
    hits=[n for n in hits if len(n)==longest]
    if len(hits)>1:return None
    name=hits[0]
    if name in ('攻击','祝福','射击','致命','防御','冲刺','反弹','强化','生命','战斗','黑暗') and not re.fullmatch(r'(一代|二代|哈迪斯[12]?|hadesii|hades2)?'+name+r'(有什么效果|效果|是什么)?',q):
        return None
    candidates=lookup[name]
    if game:candidates=[r for r in candidates if r['game']==game]
    if not candidates:return {'answer':'','sources':[]}
    if kind=='number' and game=='hades1' and '神圣冲刺' in q and re.search('几秒|多久|时间',q):
        return {'answer':'','sources':[]}
    if kind in ('number','cost') and any(r.get('dynamic') for r in candidates):
        answers=[r for r in candidates if r.get('dynamic') in ('numeric','reviewed')]
        if len(answers)==1 and not re.search('最高级|满级|英雄品质|史诗品质|升级后',q):
            r=answers[0]
            return dict(answer=('【一代】' if r['game']=='hades1' else '【二代】')+r['answer'],sources=r['sources'],intent='effect')
        return {'answer':'','sources':[]}
    if kind=='general' and q!=name and not re.search('介绍|解释|讲讲|说说|查询|查一下|地表路线|怎么走|神圣冲刺|divinedash',q):
        if not re.fullmatch(r'(一代|二代|哈迪斯[12]?|hadesii|hades2)?'+re.escape(name),q):return None
    if name=='地表' and re.search('掉血|诅咒|生存|活|跑图|路线图|boss|首领|区域',q):return None
    if not exact and re.search('怎么配|搭配|流派|推荐|哪个好|区别|对比|叠加|怎么打|怎么选|剧情|好感|送礼|送仙酒',q):return None
    priorities={'general':['effect','identity','unlock'],'identity':['identity','effect'],'cost':['cost'],
                'unlock':['unlock'],'effect':['effect'],'number':['number']}[kind]
    if re.search('[弓枪矛拳剑炮盾][1-4一二三四]',q) and kind=='general':priorities=['identity','effect']
    if '地表' in q and kind=='general' and q not in ('地表路线','地表','地表的门','地表大门'):return None
    for target in priorities:
        chosen=[r for r in candidates if r['intent']==target]
        if not chosen:continue
        if len({x['game'] for x in chosen})!=len(chosen):return None
        parts=[]
        for r in chosen:
            label='一代' if r['game']=='hades1' else '二代'
            parts.append('【'+label+'】'+r['answer'])
        return dict(answer='\n'.join(parts),sources=list(dict.fromkeys(s for r in chosen for s in r['sources'])),intent=target)
    if kind in ('number','unlock','cost') and any(r['id'] in ('SpearSpinTravel','AthenaRushTrait','InvulnerabilityDashBoon') for r in candidates):
        return {'answer':'','sources':[]}
    return None

def safe_fallback(answer):
    return bool(answer and not re.search(r'NO_ANSWER|SILENT|[A-Za-z]+[A-Z][a-z]+|[a-zA-Z_]+\s*=|\.lua|\.sjson|[{}]|未找到|不知道|查不到|无法确定|资料不足|没找到',answer))
