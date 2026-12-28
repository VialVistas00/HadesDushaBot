"""Resolve Hades I mirror/pact icon aliases against locally installed scripts and text."""
import sys, re, os, json
from pathlib import Path
from hashlib import sha256
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'state/revision'
sys.path.insert(0,str(ROOT/'src'))
from pact_icons import LABELS
BASE=Path(os.getenv('STEAM_COMMON','D:/Steam/steamapps/common'))/'Hades/Content'
FILES=['Scripts/MetaUpgradeData.lua','Game/Text/en/HelpText.en.sjson','Game/Text/zh-CN/HelpText.zh-CN.sjson',
       'Game/Animations/GUIAnimations.sjson','Scripts/Combat.lua']
def ref(s,n):return s.count('\n',0,n)+1
def words(s):
    return {m[1]:(m[2],ref(s,m.start())) for m in re.finditer(r'Id = "(\w+)"\s+DisplayName = "([^"]+)"',s)}
def parse():
    lua,en,cn,anim,combat=[(BASE/f).read_text('utf-8-sig') for f in FILES]
    en,cn=words(en),words(cn)
    text=lua.split('MetaUpgradeOrder =',1)[1].split('ShrineClearData =',1)[0]
    ids=re.findall(r'"(\w+Upgrade)"',text)
    assert len(ids)==40 and len(set(ids))==40
    rows={}
    for i,identity in enumerate(ids):
        block=re.search(r'^\t'+identity+r'\s*=\s*\{(.*?)^\t\},?',lua,re.M|re.S)
        body=block[1]
        icon=re.search(r'\bIcon = "(\w+)"',body)[1]
        sprite=re.search(r'Name = "'+icon+r'"[^{}]*?FilePath = "([^"]+)"',anim)
        assert sprite,icon
        token,wordline=cn.get(identity,en[identity])
        key=re.fullmatch(r'\{\$Keywords\.(\w+)\}',token)[1]
        name,line=cn[key]
        assert re.fullmatch('[一-龥]{2,12}',name),name
        value=re.search(r'\bChangeValue = (-?[\d.]+)',body)
        costs=re.search(r'^\t\tCostTable = \{([^}]+)\}',body,re.M)
        ranks=len(re.findall(r'\d+',costs[1])) if costs else int(re.search(r'\bMaxInvestment = (\d+)',body)[1])
        rows[identity]=dict(id=identity,slot=(i//2+1 if i<24 else i-23),kind=('mirror' if i<24 else 'pact'),
           icon=icon,textKey=key,name=name,scriptLine=ref(lua,block.start()),iconLine=ref(anim,sprite.start()),
           keywordLocale='zh-CN' if identity in cn else 'en',keywordLine=wordline,zhLine=line,
           increment=value[1] if value else None,ranks=ranks)
    assert re.search(r'attacker.Health / attacker.MaxHealth > modifierData.HighHealthSourceMultiplierData.Threshold',combat)
    assert re.search(r'HighHealthSourceMultiplierData = \{ Threshold = 0.8, Multiplier = 1.05',lua)
    assert re.search(r'ReloadAmmoMetaUpgrade\s*=[\s\S]*?BaseValue = 5,[\s\S]*?ChangeValue = -1,',lua)
    assert all(re.search(r'BiomeSpeedShrineUpgrade_'+str(i)+r'"\s+DisplayName = "'+str(v)+':00"',(BASE/FILES[2]).read_text('utf8')) for i,v in enumerate([9,7,5],1))
    return rows
def main():
    rows=parse()
    labels={}
    def put(id,old,value):
        item=rows[id]
        assert old not in labels
        labels[old]=item['name']+value
    def pair(name,old,value=None):
        put(name+'MetaUpgrade',old,'（'+(value or old)+'）' if value!='' else '')
    def pact(name,old,value=None):
        put(name+'ShrineUpgrade',old,'（'+(value or old)+'）' if value!='' else '')
    def pct(key,rank=None):
        r=rows[key]
        n=rank or r['ranks']
        assert 0<n<=r['ranks']
        return int((Decimal(r['increment'])-1)*100*n)
    def scalar(key):
        r=rows[key]
        return int(Decimal(r['increment'])*r['ranks'])
    for key,template in [('Backstab','背刺+{}%'),('FirstStrike','满血首击+{}%'),('DarknessHeal','黑暗回血{}%'),
            ('StoredAmmoVulnerability','嵌弹增伤{}%'),('StoredAmmoSlow','嵌弹减速{}%'),('GodEnhancement','每神增伤{}%'),
            ('VulnerabilityEffectBonus','双负面增伤{}%'),('Interest','利息{}%')]:
        old=template.format(pct(key+'MetaUpgrade'))
        pair(key,old,old.replace('嵌弹减速','嵌弹减速减伤'))
    for key,template in [('DoorHeal','过门回血{}'),('Money','初始金币{}'),('Health','生命+{}'),
                         ('Ammo','额外血石{}'),('Reroll','重投房间{}'),('RerollPanel','重投祝福{}')]:
        pair(key,template.format(scalar(key+'MetaUpgrade')))
    assert rows['RerollPanelMetaUpgrade']['ranks']>=2
    pair('RerollPanel','重投祝福2')
    pair('ReloadAmmo','冥河回弹'+str(5+scalar('ReloadAmmoMetaUpgrade'))+'秒')
    pair('Stamina','额外冲刺','冲刺+1')
    pair('HighHealthDamage','满血增伤25%','生命高于80%时增伤'+str(pct('HighHealthDamageMetaUpgrade'))+'%')
    labels['生命高于80%时增伤25%']=labels['满血增伤25%']
    pair('ExtraChance','死里逃生3','3次')
    pair('ExtraChanceReplenish','百折不挠','')
    pair('PerfectDash','无情抽身','')
    for key,template in [('EnemyHealth','敌血+{}%'),('EnemySpeed','敌速+{}%')]:
        for n in (1,2):pact(key,template.format(pct(key+'ShrineUpgrade',n)))
    for key,label in [('EnemyShield','蓝心'),('ReducedLootChoices','减选')]:
        for n in range(1,rows[key+'ShrineUpgrade']['ranks']+1):pact(key,label+str(n))
    for n in range(1,rows['BossDifficultyShrineUpgrade']['ranks']+1):put('BossDifficultyShrineUpgrade','极端措施'+str(n),str(n))
    for n in (0,1,2,3,4):
        lock=-n*int(rows['MetaUpgradeStrikeThroughShrineUpgrade']['increment'])
        pact('MetaUpgradeStrikeThrough','封镜'+str(lock) if lock else '未封镜')
    for n in (5,7,9):pact('BiomeSpeed','每区'+str(n)+'分钟')
    for key,old in [('EnemyDamage','敌伤+100%'),('HealingReduction','治疗削减100%'),('ShopPrices','物价+80%'),
        ('EnemyCount','敌量+60%'),('EnemyElite','精英强化2'),('MinibossCount','精英小头目'),
        ('ForceSell','强制卖祝福'),('TrapDamage','陷阱增伤'),('NoInvulnerability','禁无敌')]:
        pact(key,old,'取消受伤后的短暂无敌' if old=='禁无敌' else None)
    required={v for d in LABELS.values() for v in d.values()}
    assert not required-set(labels),required-set(labels)
    DEST.mkdir(exist_ok=True,parents=True)
    info=dict(schema=1,sources={f:sha256((BASE/f).read_bytes()).hexdigest() for f in FILES},entries=list(rows.values()),
              labels=labels,slots=len(LABELS),checked=len(required))
    (DEST/'hud-zh-audit.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
    (DEST/'hud-zh.json').write_text(json.dumps({'schema':1,'labels':labels},ensure_ascii=False),'utf8')
    print(len(rows),'references,',len(required),'recognizer labels,',len(labels),'total aliases')
if __name__=='__main__':main()
