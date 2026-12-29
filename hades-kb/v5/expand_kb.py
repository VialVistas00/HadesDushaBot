"""Generate the v5 expansion and leave an explicit disposition for every old gap."""
import collections,json,re
from static_lua import blocks,tables,parse,solve,KB
def retain_deferred_aliases(directory,report,cards):
    # Preserve labels only for held IDs, never their previous answer bodies.
    held={(r['game'],r['id']):r for r in report if r.get('status')=='deferred' and r.get('id')}
    if not held:return
    labels={key:set() for key in held}
    def collect(rows):
        for row in rows:
            key=row.get('game'),row.get('id')
            if key not in held:continue
            for field in ('names','aliases'):
                values=row.get(field)
                if isinstance(values,list):
                    labels[key].update(v for v in values if isinstance(v,str) and 1<len(v)<=64)
            if isinstance(row.get('name'),str):labels[key].add(row['name'])
    collect(cards)
    for file in ('cards.json','dynamic_audit.json'):
        path=directory/file
        if path.exists():collect(json.loads(path.read_text('utf-8-sig')))
    for key,row in held.items():
        names=labels[key]-{row['name']}
        if names:row['aliases']=sorted(names)

def enhance(B):
    G1,G2=B.H1,B.H2
    texts=B.texts
    cards=B.records
    from reviewed import summaries, details
    report=[]
    def title(g,k):
        return texts.get((g,k),(None,))[0]
    def append(g,k,names,kind,s,refs,**kwargs):
        if re.search(r'[{}$\\]|[A-Za-z]{5,}|[_=]',s):raise ValueError((k,s))
        B.add(g,k,names,kind,s,list(dict.fromkeys(refs)),**kwargs)
    for g in (G1,G2):
        data=tables(g)
        for gg,uid,n,d,ref in B.pending:
            if gg!=g:continue
            refs=[ref]
            base=B.expand(g,d,refs)
            for k,val in {'GodBoonPluralNoTooltip':'祝福','GodBoonNoTooltip':'祝福','HoldNoTooltip':'蓄力','ReserveManaAlt':'蓄锐','CommonWithCount':'普通','StatusPluralAlt':'诅咒','AllElementsWithCount':'四种元素'}.items():
                base=base.replace('{$Keywords.'+k+'}',val)
            base=base.replace('{$ConstantsData.Two}','2')
            s=solve(g,uid,base,data,refs)
            s=s.replace('Boss','首领').replace('按住{RU}','按住冲刺键').replace('按{A3}','按特攻键').replace('按下{RY}','用对应按键').replace('（或是隐藏在你身上……？）','')
            s=s.replace('降低-49至-25生命上限','降低25至49点').replace('变为-60至-40%','降低40%至60%').replace('射程变为+15%','射程增加15%').replace('回复生命回复','回复生命值').replace('推迟+0.5。','推迟0.5秒。').replace('恶化-','恶化')
            s=re.sub(r'(损失|缩短|降低)-(\d+)',r'\1\2',s)
            s=re.sub(r'降低-(\d+)至-(\d+)',r'降低\2至\1',s)
            s=re.sub(r'(\d)遭遇战',r'\1场遭遇战',s)
            s=re.sub(r'(\d)生命回复',r'\1点生命值',s)
            s=re.sub(r'(提升|提高|增值|增加|额外造成|加成|最多可达|最高可达)\+',r'\1',s)
            s=s.replace('的价格变为-','的价格降低').replace('所有的物品价格变为-20%金币','所有物品便宜20%')
            s=s.replace('生命值值','生命值').replace('造成+','造成额外').replace('受到+','受到额外').replace('至+','至').replace('敌人生命值时碎裂','生命值时碎裂')
            s=s.split('当前目标：')[0]
            if n=='狮牙':s='一开始造成额外伤害，此后每过一场遭遇战，伤害加成都会衰减。'
            s=s.replace('速度加快+','速度加快').replace('几率+','几率').replace('有+','有').replace('提高+','提高').replace('获得++','获得+')
            if '、' in s and 'ShrineUpgrade' in uid:s='按誓约等级依次为：'+s
            if '至' in s:s=s.replace('至额外','至')
            if re.search(r'[\d%一-鿿]$',s):s+='。'
            if len(refs)>1 and re.search(r'\d',s) and not 'ShrineUpgrade' in uid:
                s='基础效果：'+s
            invalid=bool(re.search(B.bad,s) or re.search(r'\+\+|--|0\.0\d%|降低-|增加-|(?:至多|最高)提升。|未使用|废弃',s+n) or len(s)<5)
            status='deferred' if invalid else ('numeric' if re.search(r'\d',s) and len(refs)>1 else 'text')
            if invalid and n in details:
                s,links=details[n]
                for x in links:
                    refs.append(data[x[1:]][1] if x.startswith('@') else g+'/Scripts/'+x.replace(':','.lua:'))
                invalid=False
                status='reviewed'
            elif invalid and n in summaries:
                s=summaries[n]
                status='summary'
                invalid=False
            if status=='deferred':
                refs.append(data[uid][1]) if uid in data else None
            if n=='冥脉宿命':refs.append('hades2/Scripts/WorldUpgradeData.lua:509-527')
            if n=='涟漪效应':refs.extend([B.textref(g,x) for x in ['OmegaHeraProjectileBoon','OmegaPoseidonProjectileBoon']])
            report.append(dict(game=g,id=uid,name=n,status=status,template=base,result=s,sources=list(dict.fromkeys(refs))))
            if invalid:continue
            append(g,uid,[n],'effect',s,refs,dynamic=status)
        reqfile='LootData.lua' if g==G1 else 'TraitData.lua'
        groups=list(blocks(g,reqfile,3 if g==G1 else 1))
        lookup={k:(parse(body),ref) for k,body,ref in groups}
        seen=set()
        for uid,body,ref in groups:
            if uid in seen or 'OneFromEachSet' not in body or uid not in data:continue
            trait,treference=data[uid]
            if 'SynergyTrait' not in str(trait.get('InheritFrom')):continue
            seen.add(uid)
            refs=[ref,treference,B.textref(g,uid)]
            options=[]
            for xs in parse(body)['OneFromEachSet'].values():
                if isinstance(xs,str):
                    xs,linkref=lookup[xs.split('.')[-1]]
                    refs.append(linkref)
                translated=[]
                for x in xs.values():
                    label=title(g,x)
                    assert label,(uid,x)
                    refs.append(B.textref(g,x))
                    if label not in translated:translated.append(label)
                assert translated
                options.append(translated)
            name=title(g,uid)
            extra={'GoodStuffBoon':'五个核心槽中还要有至少一个可用石榴升级的祝福。',
                   'ApolloSecondStageCastBoon':'还需持有「'+str(title(g,'ApolloExCastBoon'))+'」。',
                   'SuperSacrificeBoonHera':'本局需遇到宙斯和赫拉。','SuperSacrificeBoonZeus':'本局需遇到宙斯和赫拉。'}.get(uid,'')
            excluded=list(trait.get('RequiredFalseTraits',{}).values())
            for condition in trait.get('GameStateRequirements',{}).values():
                excluded+=list(condition.get('HasNone',{}).values())
            blocked=[]
            for x in excluded:
                if x!=uid and title(g,x):
                    blocked.append(title(g,x))
                    refs.append(B.textref(g,x))
            if blocked:extra+='互斥：'+'、'.join(blocked)+'。'
            msg='「'+name+'」每组至少拿一个：\n'+'\n'.join(str(i)+'）'+'、'.join(o) for i,o in enumerate(options,1))+'\n'+extra+'满足后才有机会出现。'
            names=[name]
            if uid=='ImpactBoltTrait':
                names+=['海雷双重','海雷双','雷海双重','海冲雷双','海雷双祝福']
                msg+='海神冲刺不算海神组前置。'
            append(g,uid,names,'duo',msg,refs,groups=options)
        # Weapon checks only state explicit requirements/exclusions, never infer compatibility from absence.
        aliases={r['id']:r['names'] for r in cards if r['intent']=='identity' and r['game']==g}
        tags=collections.defaultdict(list)
        requires=collections.defaultdict(list)
        for uid,(trait,ref) in data.items():
            if not title(g,uid) or uid in aliases or uid.endswith('Aspect'):continue
            excluded=list(trait.get('RequiredFalseTraits',{}).values())
            if 'RequiredFalseTrait' in trait:excluded.append(trait['RequiredFalseTrait'])
            if trait.get('RequiredTrait') in aliases:requires[trait['RequiredTrait']].append((title(g,uid),ref,B.textref(g,uid)))
            for c in trait.get('GameStateRequirements',{}).values():
                if isinstance(c,dict) and 'LastWeaponUpgradeName' in str(c.get('Path')):excluded+=list(c.get('IsNone',{}).values())
            for x in excluded:
                if x in aliases or (g==G2 and x.endswith('Aspect') and title(g,x)):
                    if x!=uid and title(g,uid)!=title(g,x):tags[x].append((title(g,uid),ref,B.textref(g,uid)))
        for uid in sorted(set(tags)|set(requires)):
            items=tags[uid]
            names=aliases.get(uid) or [title(g,uid)]
            refs=[v for _,r,t in items for v in (r,t)]
            if (g,uid) in texts:refs.append(B.textref(g,uid))
            blocked=sorted({x[0] for x in items})
            positive=sorted({x[0] for x in requires[uid]})
            refs.extend(v for _,r,t in requires[uid] for v in (r,t))
            prompt=('专属联动：'+'、'.join(positive)+'。' if positive else '')
            if blocked:prompt+='明确互斥：'+'、'.join(blocked)+'。'
            append(g,uid,names,'weapon',names[0]+'。'+prompt+'未列出的组合仍要看各自前置。',refs,blocked=blocked,requires=positive)
    for row in report:
        if row['status']=='deferred':
            row['reason']={'终极躲闪':'只有占位说明，该盾牌强化没有对应的伤害提取值。','废弃披肩':'废弃条目','废弃枷锁':'废弃条目','足备':'只有文本，未找到有效升级定义。','警觉':'只有文本，未找到有效升级定义。'}[row['name']]
    retain_deferred_aliases(B.OUT,report,cards)
    B.dump(B.OUT/'dynamic_audit.json',report)
    counts=collections.Counter(x['status'] for x in report)
    assert len(report)==613
    print('dynamic:',counts)
    stories(B,append)
def stories(B,append):

    def h1(uid,names,answer,*src):
        append(B.H1,uid,names,'bond',answer,['hades1/Scripts/'+f.replace(':','.lua:') for f in src])
    h1('DusaBond',['杜莎','杜萨','杜沙','蛇发女妖','dusa','菲迪'],
       '先送到第 6 份蜜露。第 4 份后推进休息室对话，之前要有约会后续或结局记录。第 5 份后继续聊装修。休息室需至少 13 项计数装饰，必须清毛、修抓痕、铺一款地毯。杜莎在职时找她聊完工，才能送仙酒。第 7 至 10 格分别要 1、2、3、4 瓶，首瓶拿伴偶菲迪。最后一次送礼后隔一轮再找她，最终事件还要求墨纪和塔纳托斯都在家。',
       'GiftData:261-275','NPCData:24975-25029','NPCData:25053-25164','NPCData:25180-25249','NPCData:25270-25287','RunManager:4929-4939','TextLineSets:903-935')
    h1('ThanatosBond',['塔纳托斯','塔纳','死神','thanatos','莫特'],
       '送满 6 份蜜露，并看过结局或推进塔纳托斯的身世对话。先在家聊两人的关系，再在外面遇到他推进关系对话。后续竞赛中你要亲手击杀至少 8 个敌人，触发信任对话后才能送仙酒。第 7 至 10 格各用 1 瓶，首瓶拿伴偶莫特。',
       'GiftData:245-259','NPCData:20725-20735','NPCData:24350-24357','NPCData:24293-24301')
    h1('MegaeraBond',['墨纪','墨伽拉','墨盖拉','墨纪拉','megaera','巴蒂'],
       '先送 6 份蜜露并看过第一次卧室事件。见过另外两位复仇女神，推进墨纪的信任对话。隔一轮再回卧室等第二次事件；通关前后均有对应分支。之后第 7 至 10 格各送 1 瓶仙酒，首瓶拿伴偶巴蒂。',
       'GiftData:230-243','NPCData:35467-35513','DeathLoopData:3069-3116','DeathLoopData:3145-3191')
    h1('SkellyBond',['骷髅仔','骷髅哥','骷髅头','斯凯利','史凯利','skelly','瑞博'],
       '送满 6 份蜜露，解锁至少 4 个非初始武器形态，等他提出真死任务。把剑一（扎格列欧斯形态）升到满级，选中它并用这把剑击倒他。任务结束后第 7 至 9 格各送 1 瓶仙酒，首瓶拿伴偶瑞博。',
       'GiftData:277-290','EnemyData:8336-8346','EnemyData:8376-8386','EnemyData:8783-8791','WeaponUpgradeScripts:490-500')
    for r in B.records:
        if r['id']=='WorldUpgradeAltRunDoor':
            r['answer']='从十字路口走通往地表的另一道门。门被封时，先拿赫尔墨斯的祝福，推进赫卡忒谈起他的对话，再到坩埚施放「畅通无阻」：摩吕草 3 份、余烬 1 份、暗影 1 份。开门后若持续掉血，还要另解「冥脉宿命」。'
            r['sources']+=['hades2/Scripts/NPCData_Hecate.lua:3269-3284','hades2/Scripts/EnemyData_Hecate.lua:3160-3171','hades2/Scripts/DeathLoopData.lua:6955-6961']
            r['names']+=['上地表','地表门','地面路线','奥林匹斯山']
    items=['WorldUpgradeSurfacePenaltyCure','PlantGLotus','PlantFNightshade','PlantNMoss','PlantChaosThalamus']
    refs=['hades2/Scripts/WorldUpgradeData.lua:509-527','hades2/Scripts/NPCData_Moros.lua:371-385','hades2/Scripts/RequirementsData.lua:606-618']+[B.textref(B.H2,x) for x in items]
    append(B.H2,'WorldUpgradeSurfacePenaltyCure',['解开宿命羁绊','地表诅咒','冥脉宿命','地表掉血'],'surface',
           '「畅通无阻」只负责开门。先在家推进摩罗斯第二次现身，避开刚解锁他的那一夜，带着冥脉宿命去地表触发摩罗斯对话。回坩埚施放「解开宿命羁绊」，需要莲花、颠茄、青苔、混沌苞蕾各 2 份。',refs)
    append(B.H2,'SurfaceRouteLockedByTyphonKill',['地表路线'],'relock','如果你已经施放「畅通无阻」，但在特定剧情中击败堤丰后地表又被封锁，需要先推进到真结局。这道剧情锁不靠重复施法解除。',['hades2/Scripts/RequirementsData.lua:3250-3258','hades2/Scripts/DeathLoopData.lua:6955-6961'])
