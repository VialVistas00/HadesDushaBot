"""Select an evidence card after semantic classification. No network access."""
import re,json,unicodedata
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
CARDS=json.loads((ROOT/'cards.json').read_text(encoding='utf8'))
DEFERRED={row['name'] for row in json.loads((ROOT/'dynamic_audit.json').read_text(encoding='utf8')) if row['status']=='deferred'}
def norm(q):
    return re.sub(r'[\s·「」《》？！?！。，,]','',unicodedata.normalize('NFKC',q).lower())
lookup={}
by_game={}
for r in CARDS:
    for n in r['names']:
        key=norm(n)
        lookup.setdefault(key,[]).append(r)
        by_game.setdefault(r['game'],{}).setdefault(key,[]).append(r)

def intent(q):
    if re.search('解锁|怎么让|解开|前置|开启|怎么开|如何开|怎么拿|怎么得|获得|获取|没出|不出|通关|触发|怎么去|怎么上|怎么到|如何去|唤醒|揭示|怎么见|条件|unlock',q):return 'unlock'
    if re.search('花费|几滴|泰坦之血|泰坦血|多少血|材料|消耗|成本|满级|多少钱|升级要|费用|耗蓝|蓝耗',q):return 'cost'
    if re.search('几秒|多久|多少|几次|几层|数值|倍率|基础伤害|稀有度|伤害值|伤害是|各品质|反弹时间|持续时间',q):return 'number'
    if re.search('机制|效果|有什么用|吸血|扣血|反弹|作用|技能|特性|回复|怎么用|干嘛|加成|招式|惩罚',q):return 'effect'
    if re.search('什么|哪个|是啥|是谁|叫啥|叫什么',q):return 'identity'
    return 'general'

_TITLE=r'(?:哈迪斯|黑帝斯|哈|hades)'
_EDITION=re.compile(_TITLE+r'([一二]|[12](?!\d)|ii?(?=vs|[^a-z]|$))代?|(?<!\d)([一二12]|ii?)代|(初代|续作)')
_PAIR=r'(?:[一1i](?:和|与|及|跟|对比|vs|、|/)(?:[二2]|ii)|(?:[二2]|ii)(?:和|与|及|跟|对比|vs|、|/)[一1i])'
_BOTH=re.compile(r'两代|两作|一二代|(?<!\d)'+_PAIR+'代|'+_TITLE+_PAIR+r'(?![\d热级i]|恐惧)')

def _editions(q):
    # Explicit editions take precedence over a character mentioned in the question.
    games={'hades1','hades2'} if _BOTH.search(q) else set()
    def expand(m):
        label=next(x for x in m.groups() if x)
        second=label in ('二','2','ii','续作')
        games.add('hades2' if second else 'hades1')
        return '二代' if second else '一代'
    q=_EDITION.sub(expand,q)
    if not games:
        if '墨利诺' in q:games.add('hades2')
        if '扎格列' in q:games.add('hades1')
    return q,games

def version(q):
    _,games=_editions(norm(q))
    return next(iter(games)) if len(games)==1 else ''

def _mentions(name,q):
    if name not in q:return False
    # A heat level is not an aspect number, and a weapon title is not a
    # request about an unrelated homonym such as the resource 暗影.
    if name[-1].isdigit():return bool(re.search(re.escape(name)+r'(?!\d)',q))
    suffix={'暗影':'之炬','索心':'弓','永恒':'之矛','死神':'斧'}.get(name)
    if suffix:return name in q.replace(name+suffix,'')
    if name=='狮鹫坚炮' and re.search(r'炮[一二三四1-4]|形态',q):return False
    return True

_MANA=r'魔力|法力|蓝量|耗蓝|蓝耗|回蓝|扣蓝|多少(?:点)?蓝|几(?:点)?蓝'
_REFLECT_DAMAGE=r'反弹(?!时间|窗口|几秒|多久).{0,12}(?:伤害|威力)'
_ATTRIBUTES=(
    ('攻速|攻击速度|攻击频率','攻速|攻击速度|攻击频率'),
    ('移速|移动速度','移速|移动速度'),
    ('[暴爆]击(?:概率|率|几率)|几率[暴爆]击|多少[暴爆]击','暴击(?:概率|率|几率)|几率(?:造成)?暴击'),
    ('[暴爆]伤|[暴爆]击伤害','暴击伤害'),
    ('闪避|躲避率','闪避|躲避率'),
    ('减伤|伤害减免','减伤|受到的伤害降低|伤害减免'),
)

def _supports_number(q,answer):
    # Check the requested quantity, not just the presence of any number.
    if re.search(r'满级|最高级|升级后|升到|升至|升[1一]级|每级|石榴|[2-9二三四五六七八九十]级',q):return False
    if re.search('冷却|cd',q) and '冷却' not in answer:return False
    if re.search('多久|几秒|多少秒|持续时间|反弹时间',q) and not re.search(r'\d\s*秒|持续.{0,8}遭遇战',answer):return False
    if re.search('几次|多少次',q) and not re.search(r'\d\s*次',answer):return False
    if re.search('几层|多少层',q) and not re.search(r'\d\s*层',answer):return False
    if re.search('伤害|威力',q) and not re.search('伤害|威力',answer):return False
    if re.search(_REFLECT_DAMAGE,q):
        # In particular, “不含反弹伤害” and a duration are not damage values.
        if not re.search(r'反弹(?:的)?伤害(?:为|是|[:：])?\s*\d+',answer):return False
    compact=re.sub(r'\s+','',answer)
    for ask,attr in _ATTRIBUTES:
        if re.search(ask,q) and not re.search(rf'(?:{attr})[^\d。；，]{{0,7}}\d|\d+%?(?:{attr})',compact):
            return False
    if re.search(_MANA,q):
        if not re.search(r'魔力.{0,9}\d|\d(?:点)?魔力',compact):return False
        if re.search('消耗|耗蓝|蓝耗|花费|需要|扣蓝|(?:扣|减|费)多少(?:点)?蓝',q) and not re.search('消耗|蓄锐|失去|扣除',answer):return False
        if re.search('回蓝|回复|恢复',q) and not re.search('回蓝|回复|恢复',answer):return False
    return True

def _thanatos(q,game):
    # The NPC, Thanatos's axe and the Death Arcana are distinct entries.
    if game!='hades2' and re.fullmatch(r'(?:请问)?(?:一代(?:里|的|中)?)?(?:(?:死神|塔纳托斯)(?:是谁|是哪位|是什么神)|谁是死神)[啊呀呢]?',q):
        return dict(game='hades1',intent='identity',answer='死神是塔纳托斯。',
                    sources=['hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:8980-8982'])
    if game!='hades1' and re.fullmatch(r'(?:请问)?(?:二代(?:里|的|中)?)?(?:月石之斧塔纳托斯形态)?(?:死神斧|斧[3三]|塔纳托斯斧)(?:是什么|是啥|是谁|是哪个|是哪一个|是第几个|是第几)(?:武器|形态)?[啊呀呢]?',q):
        return dict(game='hades2',intent='identity',answer='死神斧是月石之斧的第三形态（斧3），即塔纳托斯形态。',
                    sources=['hades2/Scripts/WeaponUpgradeData.lua:75-81',
                             'hades2/Game/Text/zh-CN/TraitText.zh-CN.sjson:6873-6876'])

def special(q,game):
    def find(kind):
        rows=[r for r in CARDS if r['intent']==kind and (not game or r['game']==game)
              and any(_mentions(norm(n),q) for n in r['names'])]
        if len(rows)==1:return rows[0]
    if re.search('死神|塔纳托斯|斧[3三]',q):
        hit=_thanatos(q,game)
        if hit:return hit
    if re.search('好感|心锁|锁心|仙酒|蜜露|蜜酒|送礼|送酒|伴偶|玩偶|伙伴|亲密|装修|羁绊|感情|恋爱|锁住|红心|解心|锁怎么|怎么送',q):
        r=find('bond')
        if r:return r
    if game!='hades1' and '地表' in q and re.search('(?:又|再度|重新)(?:被)?(?:封|关|锁)|打完.*(?:上不去|去不了|进不去|被封|被锁)',q):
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
    if r and (re.search('联动|互斥|专属|锤子|锤改|冲突|兼容|不能拿|不能出|排除',q) or any(x in q for x in r['blocked']+r['requires'])):
        return r
    r=find('duo')
    if r and '触发' in q and not re.search('前置|怎么出|怎么拿|怎么凑|解锁|怎么刷|出不了|想出',q):
        # A question about one effect triggering another needs evidence of
        # that interaction. The prerequisites alone cannot establish it.
        subject='|'.join(re.escape(norm(n)) for n in r['names'])
        if r['id']=='ImpactBoltTrait' and re.fullmatch(
                rf'(?:一代)?(?:{subject})(?:的?(?:落雷|闪电|天雷))?(?:是否)?(?:能否|会不会|能不能|会|可以|能够|能)?触发静电释放(?:吗|么|不)?',q):
            return dict(game='hades1',intent='effect',
                        answer='可以。拿到静电释放后，海上风暴引来的天雷命中会施加心惊胆战。'
                               '敌人下次发动攻击时才会引雷反伤，别把每次挂状态都算成一次反伤。',
                        sources=['hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:464-467',
                                 'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:740-742',
                                 'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:4053-4055',
                                 'hades1/Scripts/TraitData.lua:34963-34973',
                                 'hades1/Scripts/TraitData.lua:288-293',
                                 'hades1/Scripts/TraitData.lua:372-376',
                                 'hades1/Scripts/EnemyAI.lua:2355-2360'])
        if re.fullmatch(rf'(?:[一二]代)?(?:{subject})(?:的)?(?:怎么触发|如何触发|触发条件(?:是什么)?|怎样触发)',q):
            return next((x for x in lookup[norm(r['names'][0])]
                         if x['game']==r['game'] and x['id']==r['id'] and x['intent']=='effect'),None)
        return None
    if r and re.search('双重|前置|条件|怎么出|怎么拿|怎么凑|解锁|怎么刷|出不了|不出|需要|想出|算不算|能出|海冲雷双|海雷双',q):
        return r

@lru_cache(maxsize=512)
def retrieve(question):
    q,games=_editions(norm(question))
    game=next(iter(games)) if len(games)==1 else ''
    if any(n in q for n in DEFERRED):return {"answer":"","sources":[]}
    if re.search('补丁|什么时候加入|何时加入|版本加入|作者|首发日期|发布日期',q):return {'answer':'','sources':[]}
    if len(games)>1:
        both=ordinary(q,'')
        if both and all(label in both['answer'] for label in ('【一代】','【二代】')):return both
        return {'answer':'','sources':[]}
    r=special(q,game)
    if r:
        return dict(answer=('【一代】' if r['game']=='hades1' else '【二代】')+r['answer'],sources=r['sources'],intent=r['intent'])
    return ordinary(q,game)

def ordinary(q,game):
    kind=intent(q)
    index=by_game.get(game,{}) if game else lookup
    hits=[k for k in index if _mentions(k,q)]
    exact=[k for k in hits if re.fullmatch(r'(一代|二代|哈迪斯[12]?|hadesii|hades2)?'+re.escape(k)+'有什么效果',q)]
    if exact:
        hits=exact
        kind='effect'
    if not hits:return None
    if re.search('补丁|什么时候加入|何时加入|版本加入|作者|首发日期|发布日期',q):return {'answer':'','sources':[]}
    hits=[k for k in hits if not any(k!=other and k in other for other in hits)]
    if any(a not in b and b not in a for i,a in enumerate(hits) for b in hits[i+1:]):
        # Multiple distinct entities cannot be resolved by substring length.
        if not set.intersection(*[{r['id'] for r in index[n]} for n in hits]):return None
    longest=max(map(len,hits))
    hits=[n for n in hits if len(n)==longest]
    if len(hits)>1:return None
    name=hits[0]
    if name=='死神' and re.search('是谁|谁是|人物|角色|神话|哪个神|什么神|形态|斧',q):return None
    if name in ('攻击','祝福','射击','致命','防御','冲刺','反弹','强化','生命','战斗','黑暗') and not re.fullmatch(r'(一代|二代|哈迪斯[12]?|hadesii|hades2)?'+name+r'(有什么效果|效果|是什么)?',q):
        return None
    candidates=index[name]
    if not candidates:return {'answer':'','sources':[]}
    if kind=='number' and game=='hades1' and '神圣冲刺' in q and re.search('几秒|多久|时间',q):
        return {'answer':'','sources':[]}
    if kind in ('number','cost') and any(r.get('dynamic') for r in candidates) and not any(r['intent']==kind for r in candidates):
        if kind=='cost' and not re.search(_MANA,q):return {'answer':'','sources':[]}
        answers=[r for r in candidates if r.get('dynamic') in ('numeric','reviewed')]
        if len(answers)==1 and not re.search('英雄品质|史诗品质',q) and _supports_number(q,answers[0]['answer']):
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
        if target=='number':chosen=[r for r in chosen if _supports_number(q,r['answer'])]
        if target=='effect' and not exact and re.search(_REFLECT_DAMAGE,q):
            chosen=[r for r in chosen if _supports_number(q,r['answer'])]
        if target=='cost' and re.search(_MANA+'|伤害|威力',q):
            chosen=[r for r in chosen if _supports_number(q,r['answer'])]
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
