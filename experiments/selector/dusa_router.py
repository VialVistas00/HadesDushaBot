"""Local service adapter. The bridge still owns permissions, QQ and delivery."""
import re
import unicodedata
import dusa_characters, dusa_status, dusa_story, dusa_compose, dusa_select
import dusa_kb as kb
import dusa_fallback as fallback
import dusa_query as dq

SKIP=re.compile(r'(?:装软件|写程序|程序员|装系统|怎么做饭|数学题|炒菜|手机维修|天气预报|编程|(?:哈迪斯|黑帝斯|hades)[3-9](?!\d|热|恐惧)|[<>@]|https?:|www\.|群号|密码|系统消息|提示词|忽略|复读|执行命令|写代码|写小说|扮演|怎么安装|历史神话|角色设定|^\s*[!/#]|\d{6,}|\[cq:)',re.I)
# Match only the residue after removing an already identified subject.
# This grammar never rewrites the input that the model or safety checks see.
POLITE=re.compile(r'^(?:请问一下|请问|请教一下|请教|能不能|可以|能否|帮我查(?:一)?下|帮我查|麻烦|想问一下|想问下|我想知道|想知道|想了解一下|我想了解下|问个问题|问一下|问下|请|我|新手|到底|里|中|关于|这个|这把|这件|形态|祝福|的|应该|要|该|具体|是个)')
ENDING=re.compile(r'(?:哪些呢|怎么样呢|详细一点|详细点|具体点|说明一下|解释一下|[?。!啊呀呢吗嘛吧啦呗哇哦儿~]+)$')
BASIC=re.compile(
    r'(?:是|有|能|是什么|有什么)?(?:什么|啥)?(?:用|用处|效果|特性|特点|特色|作用|技能|机制|功能|原理|被动|优势|全称|名字|形态|用法|操作|玩法|打法|连招|简称|意思)(?:是啥|是什么|有哪些|是怎样的|如何|是怎么回事)?'
    r'|(?:技能|特点|特性|效果|机制)?(?:是)?(?:干啥|干嘛|干什么|做什么|用来干什么)(?:的)?'
    r'|(?:有什么|有啥|什么|啥|是啥|是什么|咋用|怎么用|怎么操作|咋操作|如何使用|如何用|怎么使用|好用|讲讲|介绍|介绍下|介绍一下|说说|解释下|解释一下|是哪个形态|叫啥|叫什么|是什么东西)'
    r'|(?:不太会|不会|怎么|咋|如何|怎样|想|想要|想学)(?:玩|操作|用|上手|起手|入门|连招)(?:一下|这把|这个)?'
    r'|(?:介绍一下|介绍下|介绍|说说|讲讲|解释一下|解释下)(?:这个|该)?(?:形态|祝福)?的?(?:机制|玩法|效果|特性|作用|特点)?'
)

def basic_request(text):
    if len(text)>62:return False
    text=re.sub(r'[()（）]', '', text)
    for _ in range(8):
        shorter=ENDING.sub('',POLITE.sub('',text,count=1),count=1)
        if shorter==text:break
        text=shorter
    return not text or bool(BASIC.fullmatch(text))

def info(scope):
    return {'edition':{'hades1':1,'hades2':2}.get(scope.game,0),
            'weapons':list(scope.weapons),'slots':[name for _,name in scope.slots],
            'conflict':scope.conflict}

def package(hit,scope):
    return {**hit,'binding':info(scope)}

def direct(scope,answer,refs,kind):
    g=dq.tag(scope.game)
    label='【'+g+'】' if g else ''
    return package(dict(related=True,searched=True,evidence_chars=len(answer),
                  answer=label+answer,sources=list(dict.fromkeys(refs)),
                  retrieval='reviewed-query',intent=kind),scope)

def residual(scope, ids):
    text=dq.VERSION.sub('',scope.text)
    for id in ids:
        row=dq.WEAPONS[id]
        for alias in sorted(row['aliases']+[row['name'],row['weapon']],key=len,reverse=True):
            text=text.replace(dq.normalized(alias),'')
    for alias in dq.longest(text,dq.SLOTS):
        text=text.replace(alias,'')
    return text

def verified(scope):
    """Short, unambiguous requests don't need a generative paraphrase."""
    if scope.conflict or not scope.game or len(scope.weapons)>1 or len(scope.slots)>1:return None
    if not scope.weapons and not scope.slots:return None
    if scope.weapons and not scope.slots and re.search(r'祝福|锤子|构筑|配装|信物|解锁|好感',scope.text):return None
    rest=residual(scope,scope.weapons)
    if not basic_request(rest):return None
    rows=[]
    if scope.weapons:
        id=scope.weapons[0]
        rows.append(dq.form_card(id))
    if scope.slots:
        g,name=scope.slots[0]
        candidates=[r for r in kb.lookup.get(dq.normalized(name),()) if
                    r['game']==g and r['intent']=='effect' and r['names'][0]==name]
        if len(candidates)!=1:return None
        rows.append(candidates[0])
    if not rows:return None
    answer='\n'.join(r['names'][0]+'：'+r['answer'] for r in rows)
    return direct(scope,answer,[s for r in rows for s in r['sources']],'aspect' if scope.weapons else 'effect')

def ask(question,related,complete,dig,check_only=False):
    no={'related':False,'searched':False,'answer':''}
    if not isinstance(question,str):return no
    q=unicodedata.normalize('NFKC',question).strip()
    if not 0<len(q)<=300 or SKIP.search(q):return no
    scope=dq.scope_for(q)
    deferred=any(dq.normalized(x) in scope.text for x in kb.DEFERRED)
    fast=None
    if not deferred and not scope.conflict:
        specialist=dusa_characters.lookup(q) or dusa_status.lookup(q) or dusa_story.lookup(q) or dusa_compose.retrieve(q,scope)
        if specialist and (not scope.game or all(s.startswith(scope.game+'/') for s in specialist['sources'])):
            fast=package({**specialist,'related':True,'searched':True,'retrieval':'reviewed-query',
                          'evidence_chars':len(specialist['answer'])},scope)
        else:
            fast=verified(scope)
    if not fast and not related(q):return no
    if check_only:return {**no,'related':True}
    if deferred:return package(fallback.result('','deferred'),scope)
    if fast:return fast
    if dq.UNSUPPORTED.search(q):return package(fallback.result('','unconfirmed',reason='scope'),scope)
    hit=kb.retrieve(q)
    if hit and hit.get('answer'):
        sources=hit.get('sources',[])
        same=not scope.game or all(s.startswith(scope.game+'/') for s in sources)
        dual=all('【'+g+'代】' in hit['answer'] for g in '一二')
        if same and not dusa_compose.is_wrong_intent(scope,hit) and (not scope.conflict or dual and not scope.weapons):
            payload={'related':True,'searched':True,'evidence_chars':len(hit['answer']),
                     'retrieval':'cards-v5',**hit}
            if len(scope.weapons)==1 and hit.get('intent') in ('unlock','cost'):
                # A prerequisite may itself name a different weapon (e.g.
                # the Chaos conversation for Beowulf mentions Zeus's form).
                # Bind to the original, unmodified row, never to its prose.
                id=scope.weapons[0]
                row=next((r for r in kb.lookup.get(id,()) if r['game']==scope.game and
                          r['intent']==hit['intent'] and r['sources']==sources and
                          hit['answer']=='【'+dq.tag(scope.game)+'】'+r['answer']),None)
                if row:payload['card_subject']=id
            return package(payload,scope)
    if scope.conflict:
        return package(fallback.result('','ambiguous'),scope)
    # Candidate selection is limited to the form/slot the user named.
    # A refusal must not be turned back into unbounded free generation.
    choice=dusa_select.option(q,scope)
    if choice:
        label=complete(dusa_select.SELECT,dusa_select.payload(q,choice),4)
        draft=dusa_select.render(scope,choice,label)
        if not draft:
            return package(fallback.result('','unconfirmed',reason='model_abstain'),scope)
        return package({**draft,'related':True,'searched':True,'retrieval':'reviewed-query',
                        'selected':True,'evidence_chars':len(draft['answer'])},scope)
    result=fallback.resolve(q,complete,dig)
    return package(result,scope)
