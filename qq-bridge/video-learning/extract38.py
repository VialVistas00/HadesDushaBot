"""Content-addressed, source-grounded extraction. No model prose is directly publishable."""
from pathlib import Path
import re,json,hashlib,subprocess,shutil,os,time,collections
from worker import read,save,UID,B,D
ROOT=Path('D:/hades-kb')
RAW=ROOT/'raw'
OUT=D/'v38'
OUT.mkdir(exist_ok=True)
def digest(o):return hashlib.sha256(json.dumps(o,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def load(path):return path.read_text('utf-8-sig')
def checked():
 for f,h in read('manifest38.json').items():
  if hashlib.sha256(load(RAW/f).encode()).hexdigest()!=h:raise ValueError('source drift '+f)
 source=read(ROOT/'v5/cards.json')
 assert hashlib.sha256((ROOT/'v5/cards.json').read_bytes()).hexdigest()==read(B/'state/brain-v2/study-audit.json')['inputs']['cards.json']
 indexes={}
 for g in (1,2):
  src=RAW/('hades'+str(g))
  scripts=[src/'Scripts/TraitData.lua'] if g==1 else list((src/'Scripts').glob('TraitData*.lua'))
  table={}
  for f in scripts:
   for i,line in enumerate(load(f).splitlines(),1):
    m=re.match(r'^\s*(\w+)\s*=\s*(?:\{|$)',line)
    if m:table[m[1]]=str(f.relative_to(RAW)).replace('\\','/')+':'+str(i)
  texts={}
  records={}
  for x in source:
   if x['game']!='hades'+str(g) or x['intent']!='effect' or x['id'] not in table:continue
   name=x['names'][0]
   if len(name)<4 or not re.fullmatch('[一-龥]+',name):continue
   for ref in x['sources']:
    if '/zh-CN/' not in ref:continue
    f,span=ref.rsplit(':',1);a,b=map(int,span.split('-'))
    if f not in texts:texts[f]=load(RAW/f).splitlines()
    block='\n'.join(texts[f][a-1:b])
    if '"'+x['id']+'"' not in block or '"'+name+'"' not in block:continue
    tip=x['answer'].replace('基础效果：','').replace('/','和')
    if re.fullmatch('[一-龥0-9，。、：！？（）]{5,72}',tip):
     records[name]=(tip,[ref,table[x['id']]],x['id'])
    break
  indexes[g]=records
 trait=load(RAW/'hades1/Scripts/TraitData.lua')
 scripts=load(RAW/'hades1/Scripts/TraitScripts.lua')
 zh=load(RAW/'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson')
 assert '神王击' not in zh and '严冬收割' in zh
 assert 'ChillDeathThreshold = 0.10' in trait.split('InstantChillKill =',1)[1][:600]
 assert all(x in scripts.split('function CheckChillKill',1)[1][:450] for x in ['victim.Slowed','victim.Health / victim.MaxHealth <= args.ChillDeathThreshold','victim.CurrentPhase == victim.Phases'])
 indexes[1]['严冬收割']=('玩家造成伤害时对冷冻目标自动判定，剩余生命不高于百分之十才触发，多阶段敌人还须到最后阶段。',['hades1/Scripts/TraitData.lua:15138-15157','hades1/Scripts/TraitScripts.lua:88-90','hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:1979-1981'],'InstantChillKill')
 return indexes
def validate(store):
 p=subprocess.run([shutil.which('node') or r'C:\Program Files\nodejs\node.exe','gate38.mjs'],input=json.dumps(store).encode(),capture_output=True,check=True,timeout=60)
 return json.loads(p.stdout)
def new_row(g,tag,bv,page,start,tip,kind,ref,evidence,mod=False):
 return dict(mid=UID,bv=bv,game=g,weapon=tag,tip=tip,page=page,start=int(start),modded=mod,verified=True,
  source=digest([g,bv,tip,ref,evidence]),kind=kind,refs=ref,version=38)
def pieces(bv,j):
 for i in range(j['pages']):
  d=D/'full'/bv/str(i);meta=read(d/'coverage.json')
  if abs(meta['duration']-meta['audioSeconds'])>2:raise ValueError('coverage')
  for k in range(meta['groups']):
   note=read(d/(str(k)+'.lesson'))
   if note['times']!=meta['times'][6*k:6*k+6]:raise ValueError('timestamps')
   yield i+1,int(k*meta['duration']/meta['groups']),note
def build():
 indexes=checked();manual={x['bv']:x for x in read(B/'src/v32-lessons.json') if x['mid']==UID}
 jobs=read('progress.json')['jobs'];store=read('verified35.json');prior=read('linked35.json')
 audit={};reasons=collections.Counter();matches=collections.defaultdict(list);seen=set()
 defs={};proofs={}
 def add(card):
  key=(card['game'],card['weapon'],card['tip'])
  if key in seen:reasons['duplicates']+=1;return
  seen.add(key)
  defs['v38-'+digest(key)[:24]]=card
 for bv,j in jobs.items():
  if not j.get('full') or j['state'] not in ('accepted','verified','review') or not re.fullmatch('BV[A-Za-z0-9]{10}',bv):continue
  old=manual.get(bv);p=D/(bv+'.full-note')
  if not old and not p.exists():continue
  n=old or read(p)
  if n['mid']!=UID or n['bv']!=bv:continue
  g=int(n.get('game') or j.get('game') or 1)
  title=n.get('title','').replace('战衣','黑').replace('头骨','骷')
  tags=set(re.findall('[剑弓盾矛拳炮杖刀炬黑骷][1-4]',title))
  tag=old['tag'].split()[0] if old else next(iter(tags)) if len(tags)==1 else ''
  if tag not in ['弓','全武器键鼠'] and not re.fullmatch('[剑弓盾矛拳炮][1-4]' if g==1 else '[杖刀炬黑骷][1-4]',tag):tag=''
  mod=bool(re.search('mod',title,re.I));terms=indexes[g]
  rows=list(pieces(bv,j));extra=OUT/(bv+'.ocr')
  captions=read(extra)['captions'] if extra.exists() else {}
  audit[bv]=dict(segments=len(rows),previewOCR=len(captions),topics=[],unknownWeapon=not tag)
  if not tag:reasons['weapon_unknown']+=1
  from events38 import techniques,patterns
  for w,t,tip,signal in techniques(bv,old,captions):
   add(new_row(g,w,bv,1,t,tip,'technique',['v32-lessons.json:'+bv,'ocr:'+str(t)],signal,mod))
  if g==1 and tag:
   for p0,t,name,tip in patterns(rows):
    if name in terms:add(new_row(g,tag,bv,p0,t,tip,'condition',terms[name][1],name,mod))
  def mine(page,start,text,channel):
   for name,(tip,refs,ident) in terms.items():
    if name not in text:continue
    if any(ident.startswith(prefix) and not tag.startswith(w) for prefix,w in [('Shield','盾'),('Spear','矛'),('Bow','弓'),('Sword','剑'),('Gun','炮'),('Fist','拳')]):continue
    matches[(g,name)].append(dict(bv=bv,page=page,start=start,channel=channel))
    audit[bv]['topics'].append(name)
    if not tag:continue
    if bv=='BV1QH7azuEXm' and name in ('邀宠召祸','海底激流'):continue
    if (name in ('无边神力','心碎攻击') and bv=='BV1rJDjB3Eby') or (name in ('利刃冲刺','无边神力') and bv=='BV1ty9GBJEJ8') or (name=='雷霆冲刺' and bv=='BV1q5gr6gE1j'):continue
    if name in ('严冬收割','冰寒之触','神圣盾卫') and bv in ['BV178ywB2ECN','BV1KDiqB6E86']:continue
    body='片段相关机制：'+name+'，'+tip+'不据此认定本局选取。'
    add(new_row(g,tag,bv,page,start,body,'mechanic',refs,[channel,text],mod))
  for page,start,row in rows:
   # Pronounced/subtitled actions and visual observations must independently
   # agree on the adjacent pair. Never return a free-form transcript.
   actions=r'冲刺攻击|普通攻击|特殊攻击|手动换弹|冲锋陷阵|冲刺|普攻|特攻|换弹|投弹|蓄力|横扫|架盾|收盾|特技|法阵'
   pat='('+actions+')'+'(?:后|之后|接着|然后|再|接|随后|紧接着|完成后)[，、]?(?:再|接|立即|马上)?'+'('+actions+')'
   observed='。'.join(str(v) for v in [row['scene'],row['tip'],*row.get('points',[])])
   direct=[*row.get('ocr',{}).values(),*row.get('signals',[])]
   for phrase in direct:
    if not tag or re.search('不要|不能|不建议|别|切忌|无法|错误|避免|禁止|打断|不该|失误',phrase):continue
    for first,second in re.findall(pat,phrase):
     if first==second or first not in observed or second not in observed:continue
     if observed.index(first)>observed.index(second):continue
     both=first+second
     if '换弹' in both and not tag.startswith('炮'):continue
     if any(t in both for t in ['架盾','收盾']) and not tag.startswith('盾'):continue
     if any(t in both for t in ['冲锋陷阵','横扫']) and not tag.startswith('矛'):continue
     if g==1 and '法阵' in both or g==2 and '投弹' in both:continue
     tip='片段练习：先'+first+'，再接'+second+'。按敌人动作调整时机，画面未核实具体按键和帧数。'
     add(new_row(g,tag,bv,page,start,tip,'action',['translated-action-pair','visual-note'],[phrase,observed],mod))
   mine(page,start,row['tip']+' '+row['scene'],'lesson')
   for t,text in row.get('ocr',{}).items():mine(page,int(float(t)),text,'ocr')
   for text in row.get('signals',[]):mine(page,start,text,'speech')
   for point in row.get('points',[]):mine(page,start,str(point),'events')
  for t,text in captions.items():mine(1,int(float(t)),text,'preview')
  if g==1 and tag and not re.search('转载|无祝福|禁用|禁[爱猎雷海慧冰酒战]',title):
   for god,slot in re.findall('([雷海冰战慧爱猎酒])([普特冲])',title):
    ident=dict(zip('雷海冰战慧爱猎酒','Zeus Poseidon Demeter Ares Athena Aphrodite Artemis Dionysus'.split()))[god]+dict(普='Weapon',特='Secondary',冲='Rush')[slot]+'Trait'
    for name,(effect,refs,t) in terms.items():
     if ident!=t:continue
     body='作者标题中的'+god+slot+'对应'+name+'。原版机制：'+effect
     add(new_row(g,tag,bv,1,0,body,'build',refs,title,mod))
  audit[bv]['topics']=sorted(set(audit[bv]['topics']))
 # Preserve prior IDs. Replace unsupported claims in-place, never delete records.
 fixes={
 'BV1KDiqB6E86':('神圣盾卫','机制纠错：神圣盾卫在自己受伤后才造成周围伤害并短暂反弹，和主动使用的盾牌特攻不同。'),
 'BV178ywB2ECN':('严冬收割','机制纠错：冰寒之触受伤后触发。严冬收割由玩家造成伤害时自动判定，目标须冷冻且剩余生命不高于百分之十，多阶段敌人须到最后阶段。'),
 'BV1q5gr6gE1j':('雷霆冲刺','雷霆冲刺在冲刺时引来天雷打击附近敌人，不需要另外释放一次技能。'),
 'BV1rJDjB3Eby':('无边神力','心碎攻击强化普攻并施加虚弱。无边神力在求援后才提供限时增伤，两者的触发条件不同。'),
 'BV1RLXuBmEwn':('醉酒乱舞','作者标题使用酒特。醉酒乱舞由特殊攻击施加醉酒，不能仅凭这一祝福推断有击退。')}
 for k,r in list(store.items()):
  if r.get('version')==38:continue
  if r['bv']=='BV1QH7azuEXm':
   if r['start']==1140:
    r['tip']='邀宠召祸在受伤后触发，对身边的敌人造成伤害并施加虚弱，不能主动释放。'
    refs=indexes[1]['邀宠召祸'][1]
   else:
    r['tip']='海底激流强化的是波塞冬求援，延长持续时间并拉近敌人，不能作为独立技能释放。'
    refs=indexes[1]['海底激流'][1]
  elif r['bv']=='BV16ZtxeTEJs':
   r['tip']='练关刀横扫时先稳定单冲蓄力，打冥王时优先保留躲招的冲刺。不能把取消蓄力当成操作目的。'
   refs=['v32-lessons.json:BV16ZtxeTEJs']
  elif r['bv']=='BV1ty9GBJEJ8':
   name='利刃冲刺' if r['start']==805 else '无边神力'
   r['tip']='机制核对：'+name+'，'+indexes[1][name][0]+'不能从片段推断空中连招。'
   refs=indexes[1][name][1]
  elif r['bv'] in fixes:
   name,r['tip']=fixes[r['bv']];refs=indexes[1][name][1]
   if name=='严冬收割':refs=refs+indexes[1]['冰寒之触'][1]
   if name=='无边神力':refs=refs+indexes[1]['心碎攻击'][1]
  else:
   raise ValueError('unreviewed legacy '+k)
  r.update(version=38,kind='correction',refs=refs,source=digest([r['tip'],refs]))
 for key,card in defs.items():
  if card['kind']=='build':
   from play39 import PLAYS
   if (card['bv'],card['tip'][6:8]) not in PLAYS and key not in store:
    reasons['title_only_not_a_strategy']+=1;continue
  if any(card['tip']==r['tip'] and card['weapon']==r['weapon'] for r in prior.values()):continue
  if not any(v['tip']==card['tip'] and v['weapon']==card['weapon'] for v in store.values()):store[key]=card
 for record in store.values():
  if record.get('kind')=='build':
   tip=record['tip']
   tag=record['weapon']
   if tip.startswith('作者标题中的') and tag[-1] in '1234':
    record['tip']=tag[0]+'一二三四'[int(tag[-1])-1]+tip[len('作者标题中的'):].replace('对应','，作者标题所指的是',1)
    record['source']=digest([record['tip'],record['refs'],record['bv']])
 from play39 import improve
 improve(store)
 for key in validate(store):
  if key in read('verified35.json'):raise ValueError('old record regression '+key)
  reasons['query_gate']+=1;store.pop(key)
 # Make established operating instructions the default, ahead of related mechanics.
 order={'practice':1,'technique':0,'condition':0,'action':0,'correction':1,'build':2,'mechanic':3}
 store=dict(sorted(store.items(),key=lambda x:order.get(x[1].get('kind'),0)))
 result=dict(videos=len(audit),segments=sum(x['segments'] for x in audit.values()),cards=len(store),linked=len(prior),types=dict(collections.Counter(x.get('kind','legacy') for x in store.values())),rejects=dict(reasons),terms=[len(t) for t in indexes.values()],topics=len(matches),sources=[dict(game=g,name=n,events=m) for (g,n),m in matches.items()],audit=audit)
 return store,result
def stage(live=False):
 store,result=build()
 save(OUT/'candidate.json',store);save(OUT/'report.json',result)
 if live:
  original=read('verified35.json')
  assert original.keys()<=store.keys() and all(v['version']==38 for v in store.values())
  approved=read('approved.json')
  for bv,old in approved.items():
   if not old.get('titleOnly'):continue
   for c in store.values():
    if c['kind']!='practice' or c['bv']!=bv or c['weapon']!=old['weapon']:continue
    text=c['tip'].replace('51热','高热')
    parts=text.split('。')
    short=parts[0]+'。'+next((x+'。' for x in parts[1:] if x and any(t in x for t in ('练法','先','补','别','再','可以','冲刺','贴身','利用')) and len(x)+len(parts[0])<64),'')
    if len(short)>65 or not re.fullmatch('[一-龥a-zA-Z0-9，。、“”「」（）+]{8,65}',short):continue
    old.update(tip=short,titleOnly=False,practice=True);break
  save('approved.json',approved)
  save('verified35.json',store)
  save(OUT/'published.json',result)
 print({k:v for k,v in result.items() if k not in ['audit','sources']},flush=True)
def review(ask,limit=2):
 if (D/'pause').exists():return 0
 state=read('progress.json')
 prev=read(OUT/'published.json')['audit'] if (OUT/'published.json').exists() else {}
 if all(bv in prev for bv,j in state['jobs'].items() if j.get('full') and j['state'] in ('verified','accepted','review')):return 0
 try:stage(True)
 except Exception as e:save(OUT/'pending.json',dict(at=time.time(),reason=type(e).__name__));return 0
 return 1
if __name__=='__main__':stage()
