"""Read static Lua tables only. Never import or execute game scripts."""
import re, collections, json
from functools import lru_cache
from pathlib import Path
KB=Path(__file__).resolve().parents[1]
@lru_cache(None)
def script(g,file):
    return (KB/'raw'/g/'Scripts'/file).read_text(encoding='utf-8-sig')
def blocks(g,file,level):
    lines=re.sub(r'--\[\[.*?\]\]',lambda m:'\n'*m[0].count('\n'),script(g,file),flags=re.S).splitlines()
    rx=re.compile(r'^'+'\t'*level+r'(\w+)\s*=\s*(?:\{|$)')
    for i,l in enumerate(lines):
        m=rx.match(re.sub(r'^ {2,4}(?=\w)', '\t',l.split('--')[0].rstrip()))
        if not m:continue
        if '{' not in l.split('--')[0] and (i+1==len(lines) or not lines[i+1].strip().startswith('{')):continue
        depth=0
        body=[]
        for j in range(i,min(i+1400,len(lines))):
            t=lines[j].split('--')[0].strip()
            body.append(t)
            depth+=t.count('{')-t.count('}')
            if depth==0 and (i!=j or '{' in t):break
        if depth:continue
        yield m[1],'\n'.join(body),f'{g}/Scripts/{file}:{i+1}-{j+1}'
def parse(text):
    # Missing entries and dynamic expressions are unavailable, never default to zero.
    stack=[];root=None
    for m in re.finditer(r'(?:(\w+|\[\d+\])\s*=\s*)?(\{|\}|"[^"]*"|[^\s{},="]+)',text):
        key,x=m.groups()
        if x=='}':
            if not stack:break
            stack.pop()
            if not stack:break
            continue
        if stack:
            parent=stack[-1]
            k=key or str(1+len(parent))
            if k.startswith('['):k=k[1:-1]
        if x=='{':
            val={}
            if stack:parent[k]=val
            else:root=val
            stack.append(val)
        elif stack:parent[k]=x.strip('"')
    return root or {}
def walk(t):
    if isinstance(t,dict):
        yield t
        for v in t.values():yield from walk(v)
def scalar(v,side=None):
    if isinstance(v,dict):
        if 'BaseValue' in v:return scalar(v['BaseValue'],side)
        if side and 'BaseMin' in v and 'BaseMax' in v:return scalar(v[side])
        if 'BaseMin' in v and v['BaseMin']==v.get('BaseMax'):return scalar(v['BaseMin'])
        return None
    if not isinstance(v,str) or not re.fullmatch(r'-?\d*\.?\d+(?:/\d+)?',v):return None
    a,_,b=v.partition('/')
    if b=='0':return None
    return float(a)/float(b or 1)
def convert(x,fmt):
    return {'':x,'MultipliedMoney':x,'PercentHeal':100*x,'FlatHeal':x,'SpeedModifiedDuration':x,'LuckModifiedPercent':min(100,100*x),'TimesOneHundred':100*x,'Percent':100*x,'FlatPercent':abs(100*x),'PercentDelta':100*(x-1),
       'NegativePercentDelta':100*(1-x),'FlatPercentDelta':abs(100*(1-x)),
       'TimesOneHundredPercent':10000*x,'PercentReciprocalDelta':100/x-100 if x else None}.get(fmt)
def pathval(d,k,side=None):
    for p in k.replace('[','').replace(']','').split('.'):
        if not isinstance(d,dict):return None
        d=d.get(p)
    return scalar(d,side)
@lru_cache(None)
def projectiles():
    out={}
    path='hades2/Game/Projectiles/PlayerProjectiles.sjson'
    lines=(KB/'raw'/path).read_text(encoding='utf-8-sig').splitlines()
    for i,l in enumerate(lines):
        m=re.match(r'^\s*Name = "(\w+)"',l)
        if not m:continue
        for j in range(i+1,min(i+180,len(lines))):
            if lines[j].strip()=='}' or lines[j].strip().startswith('Name = '):break
            field=re.fullmatch(r'\s*(\w+) = (\d+(?:\.\d+)?)\s*',lines[j])
            if field:out[m[1],field[1]]=float(field[2]),path+f':{i+1}-{j+1}'
    return out

def extract(t,key,side=None,refs=None):
    vals=set()
    for row in walk(t):
        if row.get('ExtractAs')!=key:continue
        base=None
        if row.get('BaseType') in ('ProjectileBase','Projectile') and refs is not None:
            item=projectiles().get((row.get('BaseName'),row.get('BaseProperty')))
            if not item:continue
            base,src=item
            refs.append(src)
            if row.get('External')=='true':
                if row.get('Format')=='TotalTargets':return base+1
                if not row.get('Format'):return base
                continue
        elif row.get('External')=='true' or row.get('BaseType'):continue
        k=row.get('Key','')
        found=[]
        if k:
            for container in walk(t):
                if any(row is x for x in container.get('ExtractValues',{}).values()) if isinstance(container.get('ExtractValues'),dict) else False:
                    found.append(pathval(container,k,side))
            if not any(v is not None for v in found):found.append(pathval(t,k,side))
            for parent in walk(t):
                report=parent.get('ReportValues')
                if isinstance(report,dict) and isinstance(report.get(k),str):
                    val=pathval(parent,report[k],side)
                    if val is None and report[k]=='ChangeValue':val=scalar(parent,side)
                    found.append(val)
        for parent in walk(t):
            if parent.get('ExtractValue') is row:
                found.append(scalar(parent.get(k or 'ChangeValue',parent),side))
        for x in found:
            if x is not None:
                value=base*x if base is not None and row.get('Format')=='MultiplyByBase' else convert(x,row.get('Format',''))
                if value is not None:vals.add(round(value,6))
    return vals.pop() if len(vals)==1 else None

def tables(g):
    data={}
    for file in sorted((KB/'raw'/g/'Scripts').glob('*.lua')):
        if not file.stem.startswith(('TraitData','ConsumableData','MetaUpgradeData','GardenData','WeaponData','FamiliarData','KeepsakeData','FamiliarShopData','WorldUpgradeData')):continue
        for uid,txt,ref in blocks(g,file.name,1):
            if len(txt)>100000:continue
            if uid in data and 'OneFromEachSet' in txt:continue
            data[uid]=(parse(txt),ref)
    return data
icons={'Ammo':'血石','MetaPoint':'黑暗','Currency':'金币','GunAmmo':'弹药','HealthDown':'生命上限','HealthUp':'生命上限','HealthRestore':'生命回复','Health':'生命值','Mana':'魔力','ManaUp':'魔力上限','ArmorTotal':'护甲','EnemyHealth':'敌人生命值','Omega':'Ω','Clock':'个时间单位','GemSmall':'宝石','BloodDropIcon':'血滴','ReRollAlt':'次重掷','SuperLockKey':'泰坦之血','GiftPoint':'蜜露','SuperGiftPoint':'仙酒','LockKey':'冥府钥匙'}
icons.update({'HealthUpTotal':'生命上限','ExtraChanceNoTooltip':'','SeedMysteryIcon':'神秘种子','RandomPom':'随机石榴','CurseAether':'以太','ShieldHealth':'层护盾','Onion':'洋葱','ManaCrystal':'点','OreFSilverIconAlt':'银矿','EarthNoTooltip':'土元素','FireNoTooltip':'火元素','WaterNoTooltip':'水元素','AirNoTooltip':'风元素','Gem':'宝石','LuciferAmmo':'地狱烈焰','RandomPomSmall':'随机石榴','PomLevel':'石榴','ExtraChance':'次死里逃生','LobAmmo':'骷髅弹药','Hammer':'代达罗斯之锤','MetaCurrencyIcon':'骨骸','MetaCurrencyIconAlt':'骨骸','MetaFabricIcon':'命运丝线','MetaFabricIconAlt':'命运丝线','MetaCardPointsCommonIcon':'尘灰','MetaCardPointsCommonIconAlt':'尘灰','MemPointsCommonIcon':'魂魄','MemPointsCommonIconAlt':'魂魄','PlantFMolyIconAlt':'摩吕草','PlantFNightshadeIconAlt':'颠茄','PlantGLotusIconAlt':'莲花','GiftPoints':'蜜露','SeedMysteryIconAlt':'神秘种子','AllElementsBoonHack':'火元素','HealthUpAlt':'生命上限','HealthRestoreAlt':'治疗','MoneyDrop':'金币','RandomLootGiftItem':'随机祝福','LastStandGiftItem':'死里逃生','GemPointsIcon':'宝石','CurseAir':'风元素','CurseEarth':'土元素','CurseFire':'火元素','CurseWater':'水元素','Omega':'Ω','HealthDown':'生命上限','Clock':'个时间单位'})
def solve(g,uid,d,data,refs):
    def sub(m):
        expr,_,fmt=m[1].partition(':')
        chain=expr.split('.')
        ident=uid
        if chain[0]=='TooltipData':
            path=chain[2:] if chain[1]=='ExtractData' else chain[1:]
        elif chain[0] in ('TraitData','ConsumableData','MetaUpgradeData','GardenData','WorldUpgradeData'):
            ident=chain[1];path=chain[2:]
        else:return m[0]
        if ident not in data:return m[0]
        t,ref=data[ident]
        if fmt not in ('','P','F'):return m[0]
        k='.'.join(path)
        if k=='RarityLevel' and uid.startswith('Force') and 'BaseBoonUpgradeKeepsake' in str(t):
            refs.extend([ref,data['BaseBoonUpgradeKeepsake'][1], 'hades2/Scripts/TraitData.lua:715-715'])
            return '普通（信物二级为稀有，三级为史诗）'
        if k=='StatDisplay1' and 'TraitName' in t and t['TraitName'] in data and not t['TraitName'].endswith('MetaUpgrade'):return m[0]
        if k=='RemainingUses' and k not in t and 'ChaosCurseRemainingEncounters' in str(t.get('InheritFrom')):
            refs.append(ref)
            t,ref=data['ChaosCurseRemainingEncounters']
        if re.fullmatch('StatDisplay[1-9]',k) and t.get('TraitName') in data:
            refs.append(ref)
            t,ref=data[t['TraitName']]
        if re.fullmatch('StatDisplay[1-9]',k):
            rows=list(t.get('ExtractValues',{}).values())
            if len(rows)!=1 or k!='StatDisplay1' or not isinstance(rows[0],dict):return m[0]
            if 'RarityLevels' in t and pathval(t,'RarityLevels.Common.Multiplier') not in (None,1):return m[0]
            if 'Percent' in rows[0].get('Format',''):fmt='P'
            k=rows[0].get('ExtractAs','')
        values=[]
        for side in ('BaseMin','BaseMax'):
            x=pathval(t,k,side)
            if x is None and len(path)==1:x=extract(t,k,side,refs if g=='hades2' else None)
            if x is None and isinstance(t.get('Ranks'),dict):
                for fmtrow in t.get('SimpleExtractValues',{}).values():
                    if fmtrow.get('NewProperty')!=k:continue
                    vals=[pathval(row,fmtrow['Property']) for row in t['Ranks'].values()]
                    if not vals or None in vals:continue
                    refs.append(ref)
                    if fmtrow.get('UseTimeString')=='true':return '、'.join('%g分钟'%(v/60) for v in vals)
                    vals=[v*float(fmtrow.get('Multiply',1))+float(fmtrow.get('Add',0)) for v in vals]
                    if fmtrow.get('NegativePercentDelta')=='true':vals=[(1-v)*100 for v in vals]
                    return '、'.join('%g'%v for v in vals)
                seq=[pathval(row,k) for row in t['Ranks'].values()]
                if seq and None not in seq:
                    refs.append(ref)
                    return '至'.join('%g'%v for v in sorted(set([min(seq),max(seq)])))
            if x is None:return m[0]
            values.append(round(x,5))
        refs.append(ref)
        suffix='%' if fmt=='P' else ''
        sign='+' if fmt=='P' and min(values)>0 else ''
        return '至'.join(sign+('%g'%x)+suffix for x in sorted(set(values)))
    d=re.sub(r'\{\$([^}]+)\}',sub,d)
    d=re.sub(r'\{!Icons\.([a-zA-Z0-9]+)(?:_Small)?(?:_NoTooltip|_Tooltip)?\}',lambda m:icons.get(m[1],m[0]),d)
    return d.replace('++','+').replace('%%','%').replace('+-','-').replace('。；','。').replace('生命值值','生命值').replace('生命值上限上限','生命值上限').replace('生命回复回复','生命回复')
