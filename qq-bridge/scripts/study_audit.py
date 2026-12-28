"""Offline provenance audit. Does not import or execute game scripts or modify knowledge data."""
from collections import Counter
from hashlib import sha256
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone, timedelta
import json
import os
import re

PROJECT = Path(__file__).resolve().parents[2]
RAW = PROJECT / 'hades-kb/raw'
V5 = PROJECT / 'hades-kb/v5'
COMMON = Path(os.getenv('STEAM_COMMON','D:/Steam/steamapps/common'))
LIVE = {'hades1': COMMON/'Hades/Content', 'hades2': COMMON/'Hades II/Content'}
BRIDGE = PROJECT / 'qq-bridge'
DEST = BRIDGE / 'state/revision'
HELP = 'Game/Text/zh-CN/HelpText.zh-CN.sjson:'
COST = 'Scripts/ConditionalItemData.lua:'
# Only publish these notes if the cited lines are still present in both copies.
# Unknown or changed sections require human review, never an automatic rewrite.
CHECKS = [
 ('nyx_cost', r'8888', '修复远古印记需要 8888 黑暗',
  '一代修复远古印记的工单价格为 3142 黑暗。',
  [(COST+'929-939',['NyxQuestItem =','ResourceName = "MetaPoints"','ResourceCost = 3142,']),
   (HELP+'7059-7061',['NyxQuestItem','修复远古印记']), (HELP+'97-98',['MetaPoint','黑暗'])]),
 ('sisyphus_cost',r'(?:10颗|十个)钻石','解救西西弗斯的工单要 10 颗钻石',
  '一代解救西西弗斯的「无赖之王的判决书」工单价格为 4 颗钻石。',
  [(COST+'789-799',['SisyphusQuestItem =','ResourceName = "SuperGems"','ResourceCost = 4,']),
   (HELP+'7049-7051',['SisyphusQuestItem','无赖之王的判决书']), (HELP+'107-108',['SuperGem','钻石'])]),
 ('demeter_seen',r'德墨忒尔：第一次通关后遇见','必须通关一次才能遇到德墨忒尔',
  '一代德墨忒尔的遭遇门槛是到过最终首领房间 D_Boss01，不要求先击败首领，也不保证下次一定遇到。',
  [('Scripts/LootData.lua:13334-13351',['DemeterUpgrade =','RequiredSeenRooms = { "D_Boss01" }']),
   ('Scripts/RunManager.lua:3204-3208',['RequiredSeenRooms','not HasSeenRoom']),
   ('Scripts/RunManager.lua:1841-1852',['function HasSeenRoom','GameState.RoomCountCache']),
   ('Scripts/RoomDataStyx.lua:727-750',['D_Boss01 =','BaseStyx'])]),
 ('guanyu_count',r'解锁至少五种武器的非初始形态','关羽要求在五种不同武器上各解锁形态',
  '一代关羽对形态数量的要求是累计解锁至少 5 个不同的非初始形态，同一武器的不同非初始形态可分别计数，重复升级不计。还要满足预言清单、形态界面、最终首领房间和对应对话等条件。',
  [('Scripts/NPCData.lua:7510-7523',['AchillesRevealsGuanYuAspect01','RequiredMinUnlockedWeaponEnchantments = 5','QuestLog','WeaponUpgradeScreen','D_Boss01','RequiredAnyTextLines']),
   ('Scripts/RunManager.lua:3674-3676',['GetNumUnlockedWeaponUpgrades() < requirements.RequiredMinUnlockedWeaponEnchantments']),
   ('Scripts/WeaponUpgradeScripts.lua:490-500',['function GetNumUnlockedWeaponUpgrades()','for index in pairs','not WeaponUpgradeData[weaponName][index].StartsUnlocked','numUpgrades = numUpgrades + 1'])]),
 ('weak_base',r'虚弱是降低怪物50%攻击','爱神虚弱固定降低敌人 50% 攻击',
  '一代虚弱的基础效果是敌人伤害降低 30%，强化可能改变幅度。游戏说明为至少降低 30%。',
  [(HELP+'4073-4075',['"Weak"','虚弱','30%']),
   ('Game/Projectiles/PlayerProjectiles.sjson:66-75',['"ReduceDamageOutput"','"DAMAGE_OUTPUT"','Modifier = 0.7'])])
]

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def read_file(path):
    if not path.is_file():return None
    return path.read_text(encoding='utf-8-sig')

def digest(txt):
    return None if txt is None else sha256(txt.encode('utf8')).hexdigest()

def status(items):
    for name in ('missing','invalid','drift'):
        if name in items:return name
    return 'ok' if items else 'invalid'

def get_copies(filename):
    parts=PurePosixPath(filename).parts
    if len(parts)<2 or parts[0] not in LIVE or parts[1] not in ('Game','Scripts') or '..' in parts or '\\' in filename or ':' in filename:
        raise ValueError('Unexpected reference path')
    return read_file(RAW.joinpath(*parts)),read_file(LIVE[parts[0]].joinpath(*parts[1:]))

def inventory(game,live):
    def scan(root):
        return {p.relative_to(root).as_posix():p for sub in ('Game','Scripts')
                for p in (root/sub).rglob('*') if p.suffix.lower() in {'.sjson','.json','.lua','.txt'} and p.is_file()}
    baseline=scan(RAW/game);current=scan(live)
    common=sorted(baseline.keys()&current.keys())
    drift=[k for k in common if digest(read_file(baseline[k]))!=digest(read_file(current[k]))]
    def mods(p):
        return sorted(x.name for x in (p/'Mods').glob('*') if x.is_dir())
    markers={}
    for name in ('audiover','packagever'):
        if (live/name).exists() or (RAW/game/name).exists():
            markers[name]={'raw':(read_file(RAW/game/name) or '').strip(),'steam':(read_file(live/name) or '').strip()}
    return {'rawFiles':len(baseline),'steamFiles':len(current),'common':len(common),'changed':drift,
            'rawLua':sum(k.endswith('.lua') for k in baseline),'steamLua':sum(k.endswith('.lua') for k in current),
            'rawOnly':sorted(baseline.keys()-current.keys()),'steamOnly':sorted(current.keys()-baseline.keys()),
            'mods':{'raw':mods(RAW/game),'steam':mods(live)},'markers':markers}

def audit():
    cards=load(V5/'cards.json');manifest=load(V5/'sources.json')
    guides=load(BRIDGE/'state/materials/guides-ready.json')
    report={'schema':1,'generated':datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'),
            'games':{k:inventory(k,d) for k,d in LIVE.items()},
            'sources':{},'cards':[],'guides':[],'conflicts':[]}
    report['inputs']={name:sha256(file.read_bytes()).hexdigest() for name,file in (
        ('cards.json',V5/'cards.json'),('sources.json',V5/'sources.json'),('dynamic_audit.json',V5/'dynamic_audit.json'),
        ('guides-ready.json',BRIDGE/'state/materials/guides-ready.json'))}
    paths=set(manifest)|{s.split(':')[0] for c in cards for s in c.get('sources',[])}
    for name in sorted(paths):
        try:base,new=get_copies(name)
        except (ValueError,UnicodeError,OSError):
            report['sources'][name]={'status':'invalid'};continue
        ref=manifest.get(name)
        a,b=digest(base),digest(new)
        state='missing' if base is None or new is None else 'invalid' if not ref else 'drift' if ref!=a or ref!=b else 'ok'
        report['sources'][name]={'status':state,'expected':ref,'raw':a,'steam':b,
          'rawLines':len(base.splitlines()) if base else 0,'steamLines':len(new.splitlines()) if new else 0}
    for i,c in enumerate(cards):
        refs=[]
        for src in c.get('sources',[]):
            m=re.fullmatch(r'([^:]+):(\d+)(?:-(\d+))?',src)
            state='invalid'
            if m and m[1].startswith(c['game']+'/'):
                lo=int(m[2]);hi=int(m[3] or m[2]);item=report['sources'].get(m[1],{})
                state=item.get('status','missing')
                if state not in ('invalid','missing') and not 1<=lo<=hi<=min(item['rawLines'],item['steamLines']):state='invalid'
            refs.append({'source':src,'status':state})
        report['cards'].append({'index':i,'id':c['id'],'game':c['game'],'intent':c['intent'],'name':c['names'][0],
             'status':status([r['status'] for r in refs]),'refs':refs})
    for i,g in enumerate(guides):
        title=g['title'];sec=g['section'];txt=g['text'];old=g.get('obsolete') is True
        date=re.search(r'(?<!\d)(20[12]\d)(?=[年./-]|$)',title)
        version=re.search(r'(?<![.\d])([12]\.\d{1,6})(?![.\d])',title)
        ea=bool(re.search('早期体验|抢先体验|\\bEA\\b',title,re.I))
        entry={'index':i,'game':g['game'],'title':title,'section':sec,
               'year':int(date[1]) if date else None,'version':version[1] if version else None,
               'obsolete':old,'ea':ea,'status':'ea' if ea else 'obsolete' if old else 'dated' if date or version else 'undated',
               'conflicts':[]}
        if g['game']==1:
            for code,pattern,claim,correction,refs in CHECKS:
                if not re.search(pattern,txt):continue
                if code=='nyx_cost' and not re.search('尼克斯|倪克斯|混沌|黑晶|黑暗',txt):continue
                if code=='sisyphus_cost' and '西西弗斯' not in txt:continue
                valid=True;links=[]
                for ref,expected in refs:
                    links.append('hades1/'+ref)
                    f,rg=links[-1].split(':');start,end=map(int,rg.split('-'))
                    a,b=get_copies(f);evidence='\n'.join((a or '').splitlines()[start-1:end])
                    if not a or digest(a)!=digest(b) or (f in manifest and digest(a)!=manifest[f]) or not all(t in evidence for t in expected):
                        valid=False
                entry['conflicts'].append(code)
                entry['status']='conflict' if valid else 'recheck'
                report['conflicts'].append({'code':code,'game':1,'guideIndex':i,'claim':claim,
                   'correction':correction if valid else None,'sources':links,'status':'confirmed' if valid else 'recheck'})
        report['guides'].append(entry)
    refs=[r for c in report['cards'] for r in c['refs']]
    report['summary']={'cards':len(cards),'references':len(refs),'uniqueReferences':len(set(r['source'] for r in refs)),
       'manifestFiles':len(manifest),'sourceStatus':Counter(r['status'] for r in report['sources'].values()),
       'cardStatus':Counter(c['status'] for c in report['cards']),'referenceStatus':Counter(r['status'] for r in refs),
       'guideCount':len(guides),'guideStatus':Counter(g['status'] for g in report['guides']),
       'guideYears':Counter(g['year'] for g in report['guides'] if g['year']),
       'guideVersions':Counter(g['version'] for g in report['guides'] if g['version']),
       'obsolete':sum(g['obsolete'] for g in report['guides']),'ea':sum(g['ea'] for g in report['guides']),
       'confirmed':sum(c['status']=='confirmed' for c in report['conflicts']),
       'uniqueConfirmed':len({c['code'] for c in report['conflicts'] if c['status']=='confirmed'})}
    return report

def markdown(r):
    s=r['summary'];lines=['# 杜莎资料版本核查','',f"核查时间 {r['generated']}。范围为本机 Steam 安装和项目内 V5 快照，不联网。",'',
        f"核对 {s['manifestFiles']} 个来源文件、{s['cards']} 张卡片、{s['references']} 条引用（去重后 {s['uniqueReferences']} 条）。",
        f"通过文件指纹和行号检查的卡片 {s['cardStatus'].get('ok',0)} 张。与 V5 一致地按 UTF-8 去 BOM、统一换行后计算 SHA-256。行号从 1 开始并包含两端。通过只表示引用在对应版本可读，不代表卡片中的每个推论都成立。",'',
        '|游戏|相同文件|有变动|仅快照|仅 Steam|Lua 数量（快照 / 当前）|','|---|---:|---:|---:|---:|---|']
    for game,meta in r['games'].items():
        lines.append(f"|{game}|{meta['common']-len(meta['changed'])}|{len(meta['changed'])}|{len(meta['rawOnly'])}|{len(meta['steamOnly'])}|{meta['rawLua']} / {meta['steamLua']}|")
    lines+=['','文件清查仅统计 Scripts 与 Game 中的 Lua、SJSON、JSON 和 TXT。未读取存档或执行游戏脚本。额外文件通常包含未收进快照的动画等资源，不自动定性为版本变化。','']
    for game,meta in r['games'].items():
        lines.append(f"- {game} 的 Mods 目录。快照子目录 {', '.join(meta['mods']['raw']) or '无'}，当前子目录 {', '.join(meta['mods']['steam']) or '无'}。")
        for k,m in meta['markers'].items():lines.append(f"- {game} 的 {k}，快照 {m['raw']}，当前 {m['steam']}。")
    lines+=['','包和音频标记不是 Steam Build ID。Mods 目录不等于模组已加载；当前本机也不能视为经过官方校验的纯净版。','',
        '## 攻略适用范围','',f"{s['guideCount']} 段中有 {s['obsolete']} 段标为旧版，其中 {s['ea']} 段为抢先体验版。默认检索应排除旧版，历史查询须标明版本。日期来自标题，未以文件修改时间推测年份。",'',
        '标题中明确的年份和段数为 '+ '、'.join(f'{k} 年 {v} 段' for k,v in s['guideYears'].items())+'。标题明确的游戏版本为 '+ '、'.join(f'{k}（{v} 段）' for k,v in s['guideVersions'].items())+'。','',
        '## 需要优先复核的攻略','',f"针对可用脚本核对的条目，确认 {s['uniqueConfirmed']} 类冲突，覆盖 {s['confirmed']} 段。其余段落未逐句核验。下标从 0 开始，对应 guides-ready.json。",'']
    for code in dict.fromkeys(c['code'] for c in r['conflicts']):
        batch=[c for c in r['conflicts'] if c['code']==code]; c=batch[0]
        lines+=['### '+c['claim'],'',c['correction'] or '脚本与预期字段不匹配，等待重新核实。','',
                '涉及段落 '+', '.join(str(x['guideIndex']) for x in batch)+'。参考 '+'、'.join('&#96;'+s+'&#96;' for s in c['sources'])+'。','']
    return '\n'.join(lines).replace('&#96;',chr(96))

if __name__=='__main__':
    result=audit()
    DEST.mkdir(parents=True,exist_ok=True)
    (DEST/'study-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    if result['summary']['cardStatus'].get('ok')==result['summary']['cards']:
        baseline=DEST/'baseline'
        baseline.mkdir(exist_ok=True)
        (baseline/'study-audit.json').write_text(json.dumps({k:result[k] for k in ['inputs','summary','generated']},ensure_ascii=False),'utf8')
    (DEST/'study-audit.md').write_text(markdown(result),'utf8')
    print(json.dumps(result['summary'],ensure_ascii=False))
