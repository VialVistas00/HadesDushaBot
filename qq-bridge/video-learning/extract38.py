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
def translation_matches(lines,span,ident,name):
 # An effect reference starts at its own Id and may include a base trait,
 # description and closing brace. Never join evidence across records.
 bounds=re.fullmatch(r'([1-9][0-9]{0,8})-([1-9][0-9]{0,8})',span)
 if not bounds:return False
 start,end=map(int,bounds.groups())
 if not start<=end<=len(lines) or end-start>4:return False
 block=[line.strip() for line in lines[start-1:end]]
 if not re.fullmatch(r'Id\s*=\s*"'+re.escape(ident)+'"',block.pop(0)):return False
 if block and re.fullmatch(r'InheritFrom\s*=\s*"[^"]+"',block[0]):block.pop(0)
 if not block or not re.fullmatch(r'DisplayName\s*=\s*"'+re.escape(name)+'"',block.pop(0)):return False
 if block and re.fullmatch(r'Description\s*=\s*"(?:[^"\\]|\\.)*"',block[0]):block.pop(0)
 return block in ([],['}'])

# Read only table literals. Never execute the Lua sources.
_LUA_IGNORE=re.compile(r"""(?:--)?\[(=*)\[.*?\]\1\]|--[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""",re.S)
_ROOT=re.compile(r'(?m)^[ \t]*(?:TraitData\s*=|TraitSetData\.(\w+)\s*=|OverwriteTableKeys\s*\(\s*TraitData\s*,)\s*\{')
_MERGE=re.compile(r'(?m)^[ \t]*OverwriteTableKeys\s*\(\s*TraitData\s*,\s*TraitSetData\.(\w+)\s*\)')
_FIELD=re.compile(r'\s*(\w+)\s*=\s*\{')

def trait_locations(files):
 locations={}
 conflicts=set()
 for path,source in files.items():
  text=_LUA_IGNORE.sub(lambda m:re.sub(r'[^\n]',' ',m[0]),source)
  merged=set(_MERGE.findall(text))
  roots={m.end()-1 for m in _ROOT.finditer(text) if not m[1] or m[1] in merged}
  depth=0
  active=False
  line=1
  offset=0
  for token in re.finditer(r'[{},;]',text):
   pos=token.start()
   line+=text.count('\n',offset,pos)
   offset=pos
   if token[0]=='{':
    if depth==0:active=pos in roots
    depth+=1
   elif token[0]=='}':
    depth-=1
    if depth<0:raise ValueError('unbalanced Lua table '+path)
   if active and depth==1 and token[0]!='}':
    field=_FIELD.match(text,pos+1)
    if not field:continue
    key=field[1]
    if key in locations:conflicts.add(key)
    locations[key]=path+':'+str(line+text.count('\n',pos,field.start(1)))
  if depth:raise ValueError('unbalanced Lua table '+path)
 return {k:v for k,v in locations.items() if k not in conflicts}

def checked():
 # Use exactly the text that passed the manifest check, even if a game
 # update replaces the files while we are building the index.
 snapshot={}
 for f,h in read('manifest38.json').items():
  if not re.fullmatch(r'hades[12]/(?:Scripts/\w+\.lua|Game/Text/zh-CN/[\w.-]+\.sjson)',f):
   raise ValueError('invalid source path')
  text=load(RAW/f)
  if hashlib.sha256(text.encode()).hexdigest()!=h:raise ValueError('source drift '+f)
  snapshot[f]=text
 def verified(f):
  if f not in snapshot:raise ValueError('unregistered source '+f)
  return snapshot[f]
 data=(ROOT/'v5/cards.json').read_bytes()
 if hashlib.sha256(data).hexdigest()!=read(B/'state/brain-v2/study-audit.json')['inputs']['cards.json']:
  raise ValueError('knowledge source drift')
 source=json.loads(data)
 indexes={}
 for g in (1,2):
  prefix=f'hades{g}/Scripts/TraitData'
  scripts=[prefix+'.lua'] if g==1 else sorted(f for f in snapshot if f.startswith(prefix))
  table=trait_locations({f:verified(f) for f in scripts})
  if g==1:chill_location=table.get('InstantChillKill')
  texts={}
  records={}
  for x in source:
   if x['game']!='hades'+str(g) or x['intent']!='effect' or x['id'] not in table:continue
   name=x['names'][0]
   if len(name)<4 or not re.fullmatch('[一-龥]+',name):continue
   for ref in x['sources']:
    if '/zh-CN/' not in ref:continue
    f,sep,span=ref.rpartition(':')
    if not sep:continue
    if not f.startswith(f'hades{g}/Game/Text/zh-CN/'):raise ValueError('translation game mismatch')
    if f not in texts:texts[f]=verified(f).splitlines()
    if not translation_matches(texts[f],span,x['id'],name):continue
    tip=x['answer'].replace('基础效果：','').replace('/','和')
    if re.fullmatch('[一-龥0-9，。、：！？（）]{5,72}',tip):
     records[name]=(tip,[ref,table[x['id']]],x['id'])
    break
  indexes[g]=records
 trait=verified('hades1/Scripts/TraitData.lua')
 scripts=verified('hades1/Scripts/TraitScripts.lua')
 zh=verified('hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson')
 # Verify the specific trait, handler and translation, not a substring
 # elsewhere in the same source file.
 def evidence(text,pattern,name):
  match=re.search(pattern,text,re.M)
  if not match:raise ValueError('changed mechanic: '+name)
  start=text.count('\n',0,match.start())+1
  return f'{name}:{start}-{start+match[0].count(chr(10))}'
 if '神王击' in zh:raise ValueError('unexpected translation')
 refs=[
  evidence(trait,r'^[ \t]*InstantChillKill\s*=\s*\{[^}]{0,500}(?:\}[^{}]{0,500})?OnDamageEnemyFunction\s*=\s*\{\s*FunctionName\s*=\s*"CheckChillKill",\s*FunctionArgs\s*=\s*\{\s*ChillDeathThreshold\s*=\s*0\.10\s*,','hades1/Scripts/TraitData.lua'),
  evidence(scripts,r'^function CheckChillKill\s*\(\s*args,\s*attacker,\s*victim\s*\)\s*if attacker == CurrentRun\.Hero and victim\.Slowed and not victim\.IsDead and victim\.Health / victim\.MaxHealth <= args\.ChillDeathThreshold and \( victim\.Phases == nil or victim\.CurrentPhase == victim\.Phases \) then\s*FireWeaponFromUnit\(\{\s*Weapon = "DemeterChillKill",','hades1/Scripts/TraitScripts.lua'),
  evidence(zh,r'^[ \t]*Id\s*=\s*"InstantChillKill"\s*DisplayName\s*=\s*"严冬收割"','hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson')]
 if refs[0].split('-',1)[0]!=chill_location:
  raise ValueError('ambiguous or misplaced InstantChillKill')
 indexes[1]['严冬收割']=('玩家造成伤害时对冷冻目标自动判定，剩余生命不高于百分之十才触发，多阶段敌人还须到最后阶段。',refs,'InstantChillKill')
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
# Reviewed inputs for the handwritten corrections below. A later patch
# must not inherit a previous conclusion merely by keeping its display name.
CORRECTION_INPUTS={
 '严冬收割':('InstantChillKill','玩家造成伤害时对冷冻目标自动判定，剩余生命不高于百分之十才触发，多阶段敌人还须到最后阶段。'),
 '冰寒之触':('DemeterRetaliateTrait','受到伤害后，会对敌人造成伤害，并将其彻底冷冻。'),
 '无边神力':('OnWrathDamageBuffTrait','求援后，提高你造成的所有伤害。持续时间15秒。'),
 '心碎攻击':('AphroditeWeaponTrait','普通攻击更强，可以施加虚弱。'),
 '神圣盾卫':('AthenaRetaliateTrait','受到伤害后，会对附近的敌人造成伤害，并产生短暂的反弹效果。'),
 '雷霆冲刺':('ZeusRushTrait','冲刺引来一道天雷，打击邻近的敌人。'),
 '醉酒乱舞':('DionysusSecondaryTrait','特殊攻击施加醉酒。'),
 '邀宠召祸':('AphroditeRetaliateTrait','受到伤害后，会对附近的敌人造成伤害，并施加虚弱效果。'),
 '海底激流':('PoseidonShoutDurationTrait','求援会将敌人拉近，持续时间更长。'),
 '利刃冲刺':('AresRushTrait','冲刺在起点生成剑刃旋风。')}

def hold(store,held,key,issues):
 card=store[key]
 if key in held and held[key]['original']!=card:raise ValueError('mechanic archive conflict')
 reason='missing_source' if 'missing_source' in issues.values() else 'changed_effect'
 held[key]=dict(original=card,reason=reason,issues=issues,needsReview=True)
 del store[key]

def refresh_mechanics(store,indexes):
 # Archive in the same transaction as the answer snapshot. Never infer
 # a new video observation from an edited game effect.
 published=OUT/'published.json'
 held=read(published).get('mechanicReview',{}) if published.exists() else {}
 for key,card in list(store.items()):
  if card.get('version')!=38 or card.get('kind')!='mechanic':continue
  match=re.fullmatch(r'片段相关机制：([^，]+)，(.+)不据此认定本局选取。',card['tip'])
  if not match:raise ValueError('unknown mechanic template')
  name,effect=match.groups()
  term=indexes[card['game']].get(name)
  if not term or not term[1] or term[0]!=effect:
   hold(store,held,key,{name:'missing_source' if not term or not term[1] else 'changed_effect'})
  elif card['refs']!=term[1]:
   refs=term[1]
   store[key]=dict(card,refs=refs,source=digest([card['source'],term[2],refs]))
 return held

def action_pairs(text):
 from mine39 import enemy_action,is_move,action_tokens,linked_actions,evidence_sentences,action_scopes,_REQUIRES
 # Do not infer a combo from token order across clauses, evidence fields,
 # or a third action. Keep both links of an explicit three-step sequence.
 for sentence in evidence_sentences(text):
  for sentence,negative in action_scopes(sentence):
   # Generic practice cards cannot express prerequisites. A conditional
   # warning still vetoes the pair even if a separate note recommends it.
   if not negative and _REQUIRES.search(sentence):continue
   tokens=list(action_tokens(sentence))
   for a,b in zip(tokens,tokens[1:]):
    if enemy_action(sentence[:a[1]]):continue
    first,second=a[0],b[0]
    if first==second or not is_move(first) or not is_move(second):continue
    if linked_actions(sentence,a,b,negative):
     yield (first,second),negative

def build(eligible=None):
 indexes=checked();manual={x['bv']:x for x in read(B/'src/v32-lessons.json') if x['mid']==UID}
 jobs=read('progress.json')['jobs'];store=read('verified35.json');prior=read('linked35.json')
 held=refresh_mechanics(store,indexes)
 audit={};reasons=collections.Counter();matches=collections.defaultdict(list);seen=set()
 defs={};action_sources=set()
 published=OUT/'published.json'
 action_review=read(published).get('actionReview',{}) if published.exists() else {}
 def add(card):
  key=(card['game'],card['weapon'],card['tip'])
  if card['kind']=='action':action_sources.add((card['bv'],*key))
  slot='v38-'+digest(key)[:24]
  if key in seen:
   reasons['duplicates']+=1
   previous=defs[slot]
   if card['bv']!=previous['bv'] or card['kind']!=previous['kind']:return
   if card['kind'] not in ('mechanic','action'):return
   def rank(r):return (r.get('positionKind') not in ('speech','subtitle','ocr'),r['page'],r['start'])
   if rank(card)>=rank(previous):return
  seen.add(key)
  defs[slot]=card
 for bv,j in jobs.items():
  if eligible is not None and bv not in eligible:continue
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
  pages=j.get('pages')
  complete=(type(pages) is int and pages>0 and type(j.get('chunks')) is int and
            len(rows)==j['chunks'] and pages<=len(rows) and {r[0] for r in rows}==set(range(1,pages+1)))
  if complete and tag:
   audit[bv]['actionCoverage']=dict(game=g,weapon=tag,pages=pages,chunks=len(rows))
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
    card=new_row(g,tag,bv,page,start,body,'mechanic',refs,[page,start,channel,text],mod)
    card['positionKind']=channel if channel in ('speech','subtitle','ocr') else 'segment'
    add(card)
  for page,start,row in rows:
   # Pronounced/subtitled actions and visual observations must independently
   # agree on the adjacent pair. Never return a free-form transcript.
   observed='。'.join(str(v) for v in [row['scene'],row['tip'],*row.get('points',[])])
   from mine39 import direct_mentions
   direct=list(direct_mentions(page,start,row))
   visual=list(action_pairs(observed))
   supported={pair for pair,negative in visual if not negative}
   blocked={pair for pair,negative in visual if negative}
   cues=[]
   for position,channel,phrase in direct:
    mine(page,position,phrase,channel)
    pairs=list(action_pairs(phrase))
    blocked.update(pair for pair,negative in pairs if negative)
    cues.append((position,channel,phrase,pairs))
   for position,channel,phrase,pairs in cues:
    for pair,negative in pairs:
     if not tag or negative or pair not in supported or pair in blocked:continue
     first,second=pair
     both=first+second
     if '换弹' in both and not tag.startswith('炮'):continue
     if any(t in both for t in ['架盾','收盾']) and not tag.startswith('盾'):continue
     if any(t in both for t in ['冲锋陷阵','横扫']) and not tag.startswith('矛'):continue
     if g==1 and '法阵' in both or g==2 and '投弹' in both:continue
     tip='片段练习：先'+first+'，再接'+second+'。按敌人动作调整时机，画面未核实具体按键和帧数。'
     card=new_row(g,tag,bv,page,position,tip,'action',['translated-action-pair','visual-note'],[page,position,channel,phrase,observed],mod)
     card['positionKind']=channel
     add(card)
   mine(page,start,row['tip']+' '+row['scene'],'lesson')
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
  existing=r.get('version')==38
  if existing and r.get('kind')!='correction':continue
  if r.get('game')!=1 or r.get('mid')!=UID:raise ValueError('correction identity mismatch')
  names=[]
  if r['bv']=='BV1QH7azuEXm':
   if r['start']==1140:
    tip='邀宠召祸在受伤后触发，对身边的敌人造成伤害并施加虚弱，不能主动释放。'
    names=['邀宠召祸']
   else:
    tip='海底激流强化的是波塞冬求援，延长持续时间并拉近敌人，不能作为独立技能释放。'
    names=['海底激流']
  elif r['bv']=='BV16ZtxeTEJs':
   tip='练关刀横扫时先稳定单冲蓄力，打冥王时优先保留躲招的冲刺。不能把取消蓄力当成操作目的。'
   refs=['v32-lessons.json:BV16ZtxeTEJs']
  elif r['bv']=='BV1ty9GBJEJ8':
   name='利刃冲刺' if r['start']==805 else '无边神力'
   tip='机制核对：'+name+'，'+CORRECTION_INPUTS[name][1]+'不能从片段推断空中连招。'
   names=[name]
  elif r['bv'] in fixes:
   name,tip=fixes[r['bv']];names=[name]
   if name=='严冬收割':names.append('冰寒之触')
   if name=='无边神力':names.append('心碎攻击')
  else:
   raise ValueError('unreviewed legacy '+k)
  if existing and r['tip']!=tip:raise ValueError('unreviewed correction text')
  if names:
   terms=indexes[1]
   issues={}
   for name in names:
    term=terms.get(name)
    if not term or not term[1]:issues[name]='missing_source'
    elif term[2]!=CORRECTION_INPUTS[name][0]:issues[name]='changed_id'
    elif term[0]!=CORRECTION_INPUTS[name][1]:issues[name]='changed_effect'
   if issues:
    if not existing:raise ValueError('legacy correction lacks evidence')
    hold(store,held,k,issues)
    continue
   refs=[ref for n in names for ref in terms[n][1]]
  r.update(version=38,kind='correction',tip=tip,refs=refs,source=digest([tip,refs]))
 # Negative evidence is meaningful only after reviewing the entire source.
 # Collect support before global deduplication so a different BV cannot
 # either validate an old clip or hide a valid occurrence in the old BV.
 for key,card in list(store.items()):
  if card.get('version')!=38 or card.get('kind')!='action' or card.get('mid')!=UID:continue
  bv=card['bv']
  coverage=audit.get(bv,{}).get('actionCoverage')
  if not coverage or (card['game'],card['weapon'])!=(coverage['game'],coverage['weapon']):continue
  if not 1<=card['page']<=coverage['pages']:continue
  if (bv,card['game'],card['weapon'],card['tip']) in action_sources:continue
  if key in action_review and action_review[key]['original']!=card:raise ValueError('action archive conflict')
  action_review[key]=dict(original=card,needsReview=True,reason='unsupported_sequence',coverage=coverage)
  del store[key]
 for key,card in defs.items():
  while key in action_review and card['kind']=='action':
   key='v38-action-'+digest([key,card['bv']])[:24]
  if card['kind']=='build':
   from play39 import PLAYS
   if (card['bv'],card['tip'][6:8]) not in PLAYS and key not in store:
    reasons['title_only_not_a_strategy']+=1;continue
  if key in store and card['kind'] in ('mechanic','action'):
   existing=store[key]
   identity=('mid','bv','game','weapon','kind','tip')
   if (existing.get('verified') is True and card.get('positionKind') in ('speech','subtitle','ocr')
       and all(existing.get(field)==card[field] for field in identity)):
    existing.update({field:card[field] for field in ('page','start','positionKind','source')})
   continue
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
 result=dict(mechanicReview=held,actionReview=action_review,videos=len(audit),segments=sum(x['segments'] for x in audit.values()),cards=len(store),linked=len(prior),types=dict(collections.Counter(x.get('kind','legacy') for x in store.values())),rejects=dict(reasons),terms=[len(t) for t in indexes.values()],topics=len(matches),sources=[dict(game=g,name=n,events=m) for (g,n),m in matches.items()],audit=audit)
 return store,result
def stage(live=False):
 if live and any((D/'v39'/name).exists() for name in ('published.json','answers.json','publish.pending')):
  raise RuntimeError('Use the V3.9 publisher for this knowledge base')
 store,result=build()
 save(OUT/'candidate.json',store);save(OUT/'report.json',result)
 if live:
  original=read('verified35.json')
  if not original.keys()<=store.keys() or any(v.get('version')!=38 for v in store.values()):
   raise ValueError('legacy publication regression')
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
 print({k:v for k,v in result.items() if k not in ['audit','sources','mechanicReview','actionReview']},flush=True)
def review(ask,limit=2):
 if (D/'pause').exists():return 0
 state=read('progress.json')
 prev=read(OUT/'published.json')['audit'] if (OUT/'published.json').exists() else {}
 if all(bv in prev for bv,j in state['jobs'].items() if j.get('full') and j['state'] in ('verified','accepted','review')):return 0
 try:stage(True)
 except Exception as e:save(OUT/'pending.json',dict(at=time.time(),reason=type(e).__name__));return 0
 return 1
if __name__=='__main__':stage()
