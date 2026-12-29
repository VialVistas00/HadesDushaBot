"""Question constraints shared by the local search and synthesis stages.

Treat a rewrite as a hint about intent or ranking, never as new evidence of
a weapon, a boon or an edition. Only the application can add verified aliases.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re
import unicodedata

import dusa_kb as kb

LEXICON = json.loads(Path(__file__).with_name('dusa_lexicon.json').read_text(encoding='utf-8-sig'))
WEAPONS = LEXICON['weapons']
GENERIC = frozenset('攻击 生命 强化 战斗 祝福 射击 冲刺 致命 黑暗 反弹 防御'.split())
WEAPON_NAMES = sorted({v['weapon'] for v in WEAPONS.values()},key=len,reverse=True)
VERSION = re.compile(r'(?:哈迪斯|黑帝斯|hades|哈)\s*(ii(?![a-z])|i(?![a-z])|[一二12](?!\d))代?|(?:第)?([一二12])代',re.I)
DIGIT = re.compile(r'[1-4一二三四]$')
ASK_NUM = re.compile('几点|每跳|每击|初始伤害|数值|面板|多少|间隔|持续时间|几秒|频率|多久|冷却|几层|几次|百分比')
ASK_RESOURCE = re.compile('花费|消耗|材料|成本|几滴|几瓶|耗蓝|回蓝量')
ASK_DURATION = re.compile('几秒|多久|持续时间|时长|间隔|频率|冷却')
ASK_LEVEL = re.compile(r'(?:[二三四五六七八九十2-9]|\d{2,})级|升级后|满级伤害|石榴升级')
PRECISION = re.compile(r'数值|具体伤害|精确|面板|几秒|多少|满级|材料|费用|前置|解锁|触发条件|间隔|持续时间|时长|怎么拿|怎样获得|怎么获得|消耗|耗蓝|几滴')
UNSUPPORTED = re.compile('旧版|补丁|改动历史|何时加入|首次加入|发布日|首发日期|视频中|视频里|视频笔记|群友|这局|本局|截图|名人堂|通关记录',re.I)

def normalized(s):
    return kb.norm(unicodedata.normalize('NFKC',s))

def game(g):
    return 'hades'+str(g)

def tag(g):
    return {'hades1':'一代','hades2':'二代'}.get(g,'')

def aliases():
    forms={}
    slots={}
    for id,entry in WEAPONS.items():
        for name in entry['aliases']:
            forms.setdefault(normalized(name),set()).add(id)
    for choices in LEXICON['slots'].values():
        for entry in choices:
            for name in entry['aliases']:
                slots.setdefault(normalized(name),set()).add((game(entry['game']),entry['name']))
    return forms,slots

FORMS,SLOTS=aliases()

def longest(text,table):
    # Skip nested aliases. Do not manufacture a weapon from 弓42热 / 弓3热.
    hits=[]
    for n in table:
        if n not in text:continue
        if DIGIT.search(n):
            # A separated second number denotes the requested difficulty,
            # not a continuation of the form index. Literal "弓3热" is heat.
            digit=r'\d' if n[-1].isdigit() else r'十'
            if not re.search(re.escape(n)+r'(?!'+digit+r'|热|恐惧|秒|级|层|点|次|个|把|阶段|代|h(?![a-z]))',text):
                continue
        hits.append(n)
    return [n for n in hits if not any(n!=m and n in m for m in hits)]

@dataclass(frozen=True)
class Scope:
    game: str
    weapons: tuple
    slots: tuple
    conflict: bool
    text: str
    terms: tuple

def scope_for(q):
    text=normalized(q)
    _,versions=kb._editions(text)
    if re.search(r'\d+(?:热度?|h(?![a-z]))|热度\d+',text):versions.add('hades1')
    if re.search(r'\d+恐惧|恐惧\d+',text):versions.add('hades2')
    # Keep separators after a numbered weapon until its boundary is known.
    raw=unicodedata.normalize('NFKC',q).lower()
    raw=re.sub(r'(?<=[1-4一二三四])[\s，,。·]+(?=(?:\d|热度|恐惧))','·',raw)
    raw=re.sub(r'\s+','',raw)
    raw=re.sub(r'(?<=[1-4一二三四])(?=(?:热度|恐惧)\d)', '·', raw)
    if re.search('喀戎.{0,5}(商店|折扣|打折|好感|蜜露|信物|心锁|送礼)',raw):
        raw=raw.replace('喀戎','卡戎')
    ids=tuple(sorted({id for n in longest(raw,FORMS) for id in FORMS[n]}))
    versions.update(game(WEAPONS[id]['game']) for id in ids)
    possible=versions.copy() or {'hades1','hades2'}
    slots=set()
    # Conversational verbs and noun boundaries aren't god abbreviations.
    slot_text=re.sub(r'(?:实战|挑战|近战|开战|战斗|我爱|最爱|喜爱|热爱|偏爱|爱上|喜欢)[的]?', ' ',text)
    for alias in longest(slot_text,SLOTS):
        choices=SLOTS[alias]|{(r['game'],r['names'][0]) for r in kb.lookup.get(alias,())
                              if r['intent'] in ('effect','number') and r['names'][0] in {k for _,k in SLOTS[alias]}}
        possible.intersection_update(v for v,_ in choices)
        slots.update(choices)
    conflict=len(versions)>1 or not possible or bool(slots and len(possible)>1)
    g=next(iter(possible)) if len(possible)==1 and not conflict else ''
    slots={p for p in slots if p[0] in possible}
    stripped=text
    for weapon in WEAPON_NAMES:
        stripped=stripped.replace(weapon,' ')
    for id in ids:
        for alias in sorted(WEAPONS[id]['aliases'],key=len,reverse=True):
            stripped=stripped.replace(normalized(alias),' ')
    names=[n for n in longest(stripped,kb.lookup) if n not in GENERIC and
           (not g or any(r['game']==g for r in kb.lookup[n]))]
    return Scope(g,ids,tuple(sorted(slots)),conflict,text,tuple(sorted(names)))

def form_card(id):
    a=WEAPONS[id]
    g=game(a['game'])
    refs=[]
    for item in a['refs']:
        file,number=item.rsplit(':',1)
        base='Game/Text/zh-CN/' if file.endswith('.sjson') else 'Scripts/'
        refs.append(g+'/'+base+file+':'+number+'-'+number)
    return dict(game=g,id='form:'+id,names=[id,a['name']],intent='aspect',
                answer=a['name']+'。'+a['mechanic']+' 操作建议：'+a['tip'],sources=refs)

def pick_cards(q,terms,scope=None):
    scope=scope or scope_for(q)
    if scope.conflict or UNSUPPORTED.search(q) or any(normalized(n) in scope.text for n in kb.DEFERRED):return []
    allowed={r['id'] for n in scope.terms for r in kb.lookup.get(n,())
             if not scope.game or scope.game==r['game']}
    for g,name in scope.slots:
        allowed.update(r['id'] for r in kb.lookup.get(normalized(name),()) if r['game']==g)
    for id in scope.weapons:
        item=WEAPONS[id]
        key=normalized(id if item['game']==1 else item['name'])
        allowed.update(r['id'] for r in kb.lookup.get(key,()) if r['game']==scope.game)
    kind=kb.intent(scope.text)
    score=[]
    for r in kb.CARDS:
        if r['id'] not in allowed or scope.game and r['game']!=scope.game:continue
        t=r['intent']
        if t=='bond' and not re.search('礼|心锁|好感|仙酒|蜜露|同伴|伴偶|感情|恋爱|装修|羁绊',q):continue
        if t=='weapon' and not re.search('强化|锤|互斥|兼容|专属|能出|冲突',q):continue
        if t=='unlock' and (kind!='unlock' or scope.weapons and '触发' in q and not re.search('唤醒|解锁|形态的?解|获得',q)):continue
        if t=='cost' and not (kind=='cost' or ASK_RESOURCE.search(q)):continue
        if t=='number' and not ASK_NUM.search(q):continue
        if t=='identity' and scope.weapons:continue
        if t=='duo' and not re.search('前置|双重|组合|触发|搭配|怎么拿|怎么出|需要',q):continue
        boost=int(bool({normalized(n) for n in r['names']}&terms))
        score.append((10*(kind==t)+3*(t=='effect')+boost,r))
    ordered=[r for _,r in sorted(score,key=lambda it:-it[0])]
    if not scope.game and len({r['game'] for r in ordered})>1:return []
    if not PRECISION.search(q):
        ordered=[form_card(id) for id in scope.weapons]+ordered
    return ordered[:7]

# Do not confuse quantities: knowing a duration or some other number
# cannot establish a frame interval, stack cap, range, or proc count.
def needs_missing_unit(q,facts):
    needs=[
        ('几帧|多少帧',r'\d+\s*帧'),
        ('几回|多少回|几下|几击|几发|几颗|几枚|几个|几次|多少次|叠满|叠几层',r'\d+\s*(?:回|下|击|发|颗|枚|个|次|层)'),
        ('几成|百分之几|多少%|几率是多少',r'\d+(?:\.\d+)?\s*%'),
        ('多少米|几米|多远|半径多大',r'\d+(?:\.\d+)?\s*(?:米|单位|码)'),
    ]
    return any(re.search(ask,q) and not re.search(unit,facts) for ask,unit in needs)

def supported(q,facts):
    if needs_missing_unit(q,facts):return False
    q=normalized(q)
    if ASK_NUM.search(q) and not kb._supports_number(q,facts):return False
    if re.search('间隔|频率',q) and not re.search(r'间隔|频率|每\s*\d+(?:\.\d+)?\s*秒',facts):return False
    if re.search('升一级|升1级|每升|每级|石榴',q) and not re.search('升级后|每级|各级',facts):return False
    if ASK_DURATION.search(q) and not re.search(r'\d+(?:\.\d+)?\s*(?:秒|帧)|永久|无冷却',facts):return False
    if re.search(r'魔力|耗蓝|蓝耗',q) and (ASK_NUM.search(q) or ASK_RESOURCE.search(q)):
        if not re.search(r'魔力.{0,9}\d+|\d+\s*(?:点)?魔力',facts):return False
    if '材料' in q and not re.search('材料|消耗|需要|花费',facts):return False
    if ASK_LEVEL.search(q) and not re.search('升级后|每级|满级|各级',facts):return False
    if ASK_NUM.search(q) and not re.search(r'\d+',re.sub(r'[盾矛拳剑炮弓杖炬黑刀斧骷][1-4]', '', facts)):return False
    return True
