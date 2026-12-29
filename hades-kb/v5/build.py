"""Compile source-linked Hades player facts and independent SFT splits."""
import re, json, hashlib, collections
from pathlib import Path

OUT = Path(__file__).resolve().parent
KB = OUT.parent
H1, H2 = 'hades1', 'hades2'
records = []
def read(p):
    return p.read_text(encoding='utf-8-sig')
def dump(p, x):
    p.write_text(json.dumps(x, ensure_ascii=False, indent=1),encoding='utf8')
def source(g, f, key, end=0):
    path = KB/'raw'/g/f
    lines = read(path).splitlines()
    hits = [i for i,t in enumerate(lines,1) if key in t]
    if len(hits)!=1:
        raise ValueError((f,key,hits[:5]))
    return f'{g}/{f}:{hits[0]}-{hits[0]+end}'
def lua(g,f,key,end):
    return source(g,'Scripts/'+f+'.lua',key,end)
def add(g,uid,names,intent,answer,refs,**extra):
    names = list(dict.fromkeys(n for n in names if n))
    assert names and refs and answer and not re.search(r'[{}$\\]|[A-Za-z]{5,}|[_=]',answer), (uid,answer)
    records.append(dict(game=g,id=uid,names=names,intent=intent,answer=answer,sources=refs,**extra))

# Use the shipped Chinese text, not the first numeric field from a Lua block.
texts={}
for g in (H1,H2):
    for filename in ('HelpText','TraitText'):
        f='Game/Text/zh-CN/'+filename+'.zh-CN.sjson'
        path=KB/'raw'/g/f
        if not path.exists():continue
        lines=read(path).splitlines()
        for i,line in enumerate(lines):
            m=re.fullmatch(r'\s*Id = "([^"]+)"\s*',line)
            if not m: continue
            uid=m[1]
            d={}
            for j in range(i+1,min(i+12,len(lines))):
                if lines[j].strip()=='}':break
                pair=re.fullmatch(r'\s*(DisplayName|Description) = "(.*)"\s*',lines[j])
                if pair:d[pair[1]]=pair[2]
            if d.get('DisplayName'):
                texts[g,uid]=(d['DisplayName'],d.get('Description',''),f'{g}/{f}:{i+1}-{j+1}')
def textref(g,uid):return texts[g,uid][2]
dash=['神圣冲刺','雅典娜冲刺','雅典娜的冲刺','雅典娜的神圣冲刺','慧冲','雅冲','盾冲反弹','divine dash']
for g,uid,ref,desc,nums in [
    (H1,'AthenaRushTrait',lua(H1,'TraitData','\tAthenaRushTrait =',86),
     '冲刺时能伤到敌人，还能把敌人的攻击弹回去。看到飞弹快碰到你时再冲，就能用这次冲刺反击。',
     '普通、稀有、史诗、英雄品质的初始冲刺伤害分别为 10、12、14、16 点。这里算的是冲刺本身，不含反弹伤害。'),
    (H2,'InvulnerabilityDashBoon',lua(H2,'TraitData_Athena','\tInvulnerabilityDashBoon =',82),
     '冲刺会伤到沿途敌人，并给你约 0.175 秒的反弹时间。尽量在攻击快命中时冲刺。',
     '普通、稀有、史诗、英雄品质的初始冲刺伤害分别为 10、15、20、25 点。反弹窗口约 0.175 秒。')]:
    refs=[textref(g,uid),textref(g,'Deflect'),ref]
    add(g,uid,dash,'effect',desc,refs)
    add(g,uid,dash,'number',nums,refs)
intro='先听阿喀琉斯说出关羽的唤醒语，再回武器架对永恒之矛念出唤醒语。'
requirements={
 '剑':('NPCData','Nyx','至少和倪克斯交谈过一次，再找她听亚瑟的唤醒语。'),
 '盾':('LootData','Chaos','先让卡俄斯谈到盾、宙斯形态或武器形态，再向卡俄斯领取唤醒语。倪克斯与卡俄斯重聚事件进行时不会触发。'),
 '弓':('LootData','Artemis','遇到阿尔忒弥斯时听她说出罗摩的唤醒语。'),
 '炮':('LootData','Zeus','遇到宙斯时听他说出路西法的唤醒语。'),
 '拳':('EnemyData','Minotaur','先让牛头人谈到拳套，再在单挑时找他听吉尔伽美什的唤醒语。')}
weapon=read(KB/'raw/hades1/Scripts/WeaponUpgradeData.lua')
costs=list(re.finditer(r'Costs = \{ ([\d, ]+)\}',weapon))
assert len(costs)==24
aspects=json.loads(read(KB/'data/aspects_full.json'))['entries']
for i,m in enumerate(costs):
    block=weapon[m.start():costs[i+1].start() if i+1<len(costs) else None]
    uid=re.search(r'^\s*(?:RequiredInvestment)?TraitName = "(\w+)"',block,re.M)[1]
    e=next(e for e in aspects if e['id']==uid)
    short=e['title'][:2]
    w,level=short
    assert int(level)==i%4+1
    name=e['title'].split('「')[1].split('」')[0]
    names=[short,w+'一二三四'[int(level)-1],e['weapon']+'第'+'一二三四'[int(level)-1]+'形态']
    if level!='1':names.append(name)
    if level=='4': names.extend([name[:-2],w+'的隐藏形态',w+'隐藏形态'])
    start=weapon[:m.start()].count('\n')+1
    ref=f'hades1/Scripts/WeaponUpgradeData.lua:{start}-{start+block[:block.index(uid)+len(uid)].count(chr(10))+6}'
    vals=list(map(int,re.findall(r'\d+',m[1])))
    title=e['weapon']+'的'+name
    refs=[ref]
    if (H1,uid) in texts: refs.append(textref(H1,uid))
    add(H1,uid,names,'identity',short+'是'+title+'。',refs)
    add(H1,uid,names,'cost',title+'从一级到五级分别消耗 '+ '、'.join(map(str,vals))+' 滴泰坦之血，共 '+str(sum(vals))+' 滴。',refs)
    if level!='4':continue
    cue=re.search(r'RequiredTextLines = \{ "(\w+)"',block)[1]
    if w=='矛':
        refs=refs+[lua(H1,'NPCData',cue+' =',13),lua(H1,'WeaponUpgradeScripts','function GetNumUnlockedWeaponUpgrades()',10),
            lua(H1,'RunManager','function HasSeenRoom(',11),lua(H1,'RoomDataStyx','\tD_Boss01 =',23),textref(H1,'QuestLog')]
        ans='不必通关，进过最终首领哈迪斯的房间就算。先买「命运小预言清单」，打开过武器形态界面，解锁至少 5 个非初始形态（重复升级不计）。回家多找阿喀琉斯聊武器，听到唤醒语后去武器架选永恒之矛，花 3 滴泰坦之血解锁。'
        add(H1,uid,names,'effect','关羽形态会降低生命上限和回复量。蓄力放出的旋转攻击命中敌人可以吸血，普通戳刺不会吸血。特攻会爆炸。',[textref(H1,uid),textref(H1,'GuanYuAspect'),lua(H1,'TraitData','\tSpearSpinTravel =',316)])
    else:
        file,npc,step=requirements[w]
        assert cue.startswith(npc)
        refs=refs+[lua(H1,file,cue+' =',13),lua(H1,'HeroData','Cue = "/VO/ZagreusHome_2027"',0)]
        ans=intro+'在'+e['weapon']+'上累计投入至少 5 滴泰坦之血。'+step+'如果刚触发其他隐藏形态对话，隔几局再试。解锁另需 3 滴泰坦之血。'
    add(H1,uid,names,'unlock',ans,refs)
route=['地表路线','地表的门','地表大门','地表','畅通无阻','奥林匹斯山路线']
refs=[lua(H2,'WorldUpgradeData','\tWorldUpgradeAltRunDoor =',19)]+[textref(H2,x) for x in ['WorldUpgradeAltRunDoor','PlantFMoly','MixerFBoss','MixerShadow']]
for intent in ('unlock','cost'):
    add(H2,'WorldUpgradeAltRunDoor',route,intent,'先推进赫卡忒谈及赫尔墨斯的对话，再到坩埚施放「畅通无阻」。需要 3 份摩吕草、1 份余烬和 1 份暗影。这解除的是地表入口的屏障。',refs)
for aspect,tool in zip('剑盾弓炮拳',['王者之圣剑','奈格灵之盾','天神之弓沙兰迦','伊甸之火','恩奇都之爪']):
    parent=next(r for r in records if r['names'][0]==aspect+'4' and r['intent']=='identity')
    uid=next(k for (g,k),(name,d,ref) in texts.items() if g==H1 and name==tool)
    parent['tool']=uid

# Reject incomplete tooltip templates instead of guessing their values.
pending=[]
skipped=collections.Counter()
def expand(g,s,refs):
    def replace(m):
        val=texts.get((g,m[1]))
        if not val:return m[0]
        refs.append(val[2])
        return val[0]
    s=re.sub(r'\{\$Keywords\.(\w+)\}',replace,s)
    s=re.sub(r'\{#[^}]*\}','',s)
    return re.sub(r'\s+','',s).strip('： ')
bad=r'[{}$\\<>_\[\]=]|[A-Za-z]{3,}|[一-龥]：$|请按|点击|选择此|按住.{0,1}键|至多提升。|最多提高。|未使用|测试用|占位|待定|…'
dupes=collections.Counter((g,n) for (g,uid),(n,d,ref) in texts.items() if d and not uid.endswith(('_Initial','_Delta','_Tray')))
protected={(r['game'],n) for r in records for n in r['names']}
for (g,uid),(n,d,ref) in texts.items():
    if not d or (g,n) in protected or not re.fullmatch('[一-鿿·]{2,15}',n):continue
    if uid.endswith(('_Initial','_Delta','_Tray')) or dupes[g,n]>1:continue
    if not (re.search('Trait$|Boon$|Keepsake$|Upgrade$|Aspect$|Weapon$|^Plant|^Mixer|^MetaUpgrade',uid) or 'TraitText.' in ref):continue
    refs=[ref]
    s=expand(g,d.split(r'\n')[0],refs).replace('：：','：').replace('若条件允许)','若条件允许）')
    # Preserve only complete sentences before optional UI stat lines.
    s=re.split(r'(?<=。)(?=[^。]{1,14}：)',s)[0]
    s=re.sub(r'\{!Icons.Health\}', '生命值',s)
    s=s.replace('{!Icons.Mana}','魔力')
    s=re.sub(r'有\{\$TooltipData\.[^}]+\}的几率','有一定几率',s)
    s=re.sub(r'持续\{\$TooltipData\.[^}]+\}秒','持续一段时间',s)
    s=re.sub(r'([加增提降低减快慢高升少长])\{\$TooltipData\.[^}]+\}%?([。，；])',r'\1\2',s)
    s=re.sub(r'造成\{\$TooltipData\.[^}]+\}次伤害','造成多次伤害',s)
    if not 8<=len(s)<=175 or re.search(bad,s) or not s.endswith(('。','！','；')) or s==n:
        pending.append((g,uid,n,d.split(r'\n')[0],ref))
        skipped['unresolved']+=1
        continue
    aspect=next((r for r in records if r.get('tool')==uid and g==H1),None)
    names=[n] if not aspect else aspect['names']+[n]
    if aspect:
        refs+=aspect['sources']
        uid=aspect['id']
    add(g,uid,names,'effect',s.rstrip('；')+('。' if s.endswith('；') else ''),list(dict.fromkeys(refs)))
# Only retain readable, source-backed recipe steps. Never mix unlock conditions into effects.
for g,bucket in json.loads(read(KB/'index/recipe_lib.json')).items():
    for uid,item in bucket.items():
        n=item['title']
        if '形态' in n or (g,n) in protected or not re.fullmatch('[一-鿿·]{3,14}',n):continue
        if item.get('tier')!='A' or not item.get('flat') or not item.get('sources'):continue
        lines=[x.strip(' ▸·') for x in item['flat']]
        if not lines or len(lines)>7 or any(re.search(bad+'|[a-zA-Z]|未知|无法|未解析|^或$|^且$',x) for x in lines):continue
        refs=[]
        for orig in item['sources']:
            hit=re.fullmatch(r'(Scripts/[\w]+\.lua): 第 (\d+)-(\d+) 行',orig)
            if not hit:break
            f,a,b=hit.groups()
            path=KB/'raw'/g/f
            if not path.is_file() or uid not in '\n'.join(read(path).splitlines()[int(a)-1:int(b)]):break
            refs.append(g+'/'+f+':'+a+'-'+b)
        if len(refs)!=len(item['sources']):continue
        if re.search('通关|当前角色| / |达成任意|以下任意|下列|持有以下|必须已在承包商处购买$',''.join(lines)):continue
        s='，'.join(lines).strip('。')+'。'
        s=s.replace('承包商设施数量达到要求，8。','先取得至少 8 项承包商设施。').replace('必须已在承包商处购买，','先在承包商处购买').replace('需要已解锁的武器，','先解锁武器').replace('（已解锁/已达成）','')
        if len(s)<8 or len(s)>180: continue
        add(g,uid,[n],'unlock',s,refs,recipe=True)

def evidence_marker(directory,ready):
    marker=directory/'evidence-generation.json'
    pending=marker.with_suffix('.tmp')
    data={name:hashlib.sha256((directory/name).read_bytes()).hexdigest()
          for name in ('cards.json','dynamic_audit.json')} if ready else {}
    dump(pending,data)
    pending.replace(marker)

if __name__=='__main__':
    import sys,expand_kb
    # Announce the first managed build before either input changes.
    if not (OUT/'evidence-generation.json').exists():
        evidence_marker(OUT,False)
    expand_kb.enhance(sys.modules[__name__])
    from dataset import export
    export(KB,OUT,records)
    dump(OUT/'cards.json',records)
    files=sorted({src.split(':')[0] for card in records for src in card['sources']})
    dump(OUT/'sources.json',{f:hashlib.sha256(read(KB/'raw'/f).encode('utf8')).hexdigest() for f in files})
    # Commit the paired inputs last. Readers never combine files from two builds.
    evidence_marker(OUT,True)
    print(len(records),collections.Counter((r['game'],r['intent']) for r in records),skipped)
