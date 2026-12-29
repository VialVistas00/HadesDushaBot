"""Assemble short, reviewed decisions for the hot QQ knowledge index."""
import json,hashlib,re,subprocess,shutil,sys,time
from pathlib import Path
from worker import D,UID,read,save
from extract38 import checked,validate
O=D/'v39'
def sha(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def row(bv,w,tag,anchor,parts,stamp,a,kind,tip):
 return dict(mid=UID,bv=bv,game=2 if w.startswith(('黑','炬','刀','杖','斧','骷')) else 1,weapon=w,tip=tip,page=1,start=stamp,verified=True,source=sha([bv,anchor,parts,kind,tip]),modded=bool(re.search('mod',a['title'],re.I)),version=38,policy=39,kind=kind,topic=tag,refs=['Mysterra:'+bv,'reviewed-application','six-question:'+tag])
class RejectedCoachCards(ValueError):
 def __init__(self,videos):
  super().__init__('rejected coach cards')
  self.videos=videos

def build(incoming=None,eligible=None):
 checked()
 sources=read(O/'sources.json');old=incoming if incoming is not None else read('verified35.json');short=read('approved.json')
 original_keys=set(old)
 records={};review={};missing=[];count=0
 for b,j in read('progress.json')['jobs'].items():
  if eligible is not None and b not in eligible:continue
  if not j.get('full'):continue
  if not re.fullmatch('BV[A-Za-z0-9]{10}',b):raise ValueError('invalid source id')
  if not (O/(b+'.six')).exists():missing.append(b);continue
  x=read(O/(b+'.six'))
  if any(record.get('mid')!=UID or record.get('bv')!=b for record in (x,sources[b])):
   raise ValueError('source identity changed')
  totals=(x.get('examined'),j.get('chunks'),sources[b].get('segments'))
  if any(type(n) is not int or n<=0 for n in totals) or len(set(totals))!=1:
   raise ValueError('invalid segment coverage')
  count+=x['examined']
  review[b]=dict(segments=x['examined'],fields=sum(bool(x) for x in x['fields'].values()),published=[])
 for p in read('profiles39.json'):
  b=p['bv'];w=p['weapon'];tag=p['topic'];anchor=p['anchor'];stamp=p['stamp']
  if b not in review:continue
  a=sources[b]
  if a['mid']!=UID or b!=a['bv']:raise ValueError('source identity changed')
  if not anchor or (anchor not in a['title'] and anchor not in a['desc']):
   raise RejectedCoachCards({b:{'profile'}})
  take,why,how,when,alt,risk=p['parts']
  if not all(isinstance(v,str) and len(v.strip())>2 for v in p['parts']):raise RejectedCoachCards({b:{'profile'}})
  main=f'{tag}：{take}，{why}。练法：{how}。{when}。注意：{risk}。'
  if tag=='盾三慧特':main='盾三慧特：先拿神圣乱舞，飞盾持续输出兼反弹。这局第三层才补慧冲和慧大，没拿混沌乱舞。把盾丢到怪群落点，自己架盾。怪离开盾圈时绕侧召回，让回程再打一次。近战挥砍仍要躲。'
  if tag=='盾三战特':main='盾三战特：这局用痛苦诅咒配不可终日，没出灭顶之灾，前期靠混沌乱舞补直伤。先给多只怪挂厄运。拿到灭顶之灾后再让盾贴住厚血怪叠加，别把每次命中都算作一次结算。'
  if tag=='盾三酒特':main='盾三酒特：醉酒乱舞负责叠醉酒，飞盾压住厚血怪，自己清杂。烈酒入喉越早拿越能利用泉水增伤，石榴集中升酒特。后期才见到烈酒，先看还能喝几次泉水。'


  alternate=f'{tag}拿不到时的替代思路：{alt}。{when}。{risk}。'
  if tag=='矛二暴雨':alternate='矛二没拿到暴雨突刺怎么办？替代练法：投矛后追矛，把强化窗口留给重点目标，改用短轮普通突刺。冲刺次数不足就提前重新调整位置，别照搬暴雨连按节奏。'
  if tag=='战衣四':alternate='战衣四特技接不上怎么办？替代练法：先完整打三段普攻，确认第三段已经起手，再练松手接特技。敌人正在抬手时先躲，别为了多塞一下特技硬站着。'
  if tag=='剑二慧普':alternate='剑二慧普没拿到双刃击剑怎么办？先用特攻打开暴击窗口，接单次冲刺攻击。没慧普就不要正面冲进飞弹，改走侧面，把冲刺留给躲招。'
  if tag=='盾四海投':alternate='盾四海投缺单体伤害怎么办？没额外血石时可以强化普攻或补酒神求援。打首领把盾冲本体也撞上去，别只让投弹边缘蹭到。'
  if tag=='盾三慧特':alternate='盾三慧特没拿到怎么办？替代思路：缺慧冲先靠架盾挡正面飞弹，留冲刺躲近战。缺慧大就等安全窗口再输出。连慧特都没出，改冰特控场或雷特补伤害，换流派后别再指望飞盾反弹。'
  if tag=='盾三雷特':alternate='盾三雷特没有爆裂回旋怎么办？这局就是无爆裂回旋通关。替代思路：先拿静电释放，再补求援。飞盾贴住首领持续打雷，等它移位再收盾，不必为了收盾爆发频繁打断覆盖。'
  if tag=='盾三战特':alternate='盾三战特没拿到灭顶之灾的替代思路：用飞盾穿过一排敌人分散挂厄运。本局前期靠混沌乱舞补直伤。不可终日会延迟结算，伤害还低时不必急着拿。'
  if tag=='盾三酒特':alternate='盾三酒特拿不到烈酒入喉怎么办？别为了找它拖到最后几间房。替代思路：优先升醉酒乱舞，打首领缺爆发可补波塞冬之援。泉水所剩无几时，烈酒能提供的成长也有限。'
  if tag=='盾四酒投':alternate='盾四酒投没拿到额外血石的替代思路：少量装弹，等敌人聚拢再冲，回收前靠普攻补伤害。如果酒投也没出，换海投保范围，但要额外补首领伤害。'
  for flavor,text in [('summary',main),('alternative',alternate)]:
   if not 12<=len(text)<=110 or re.search(r'神王击|核心一斩|神罚冲击|空中斩击|百分百|必胜|[A-Z]键',text):
    raise RejectedCoachCards({b:{'coach-'+flavor}})
   card=row(b,w,tag,anchor,p['parts'],stamp,a,'coach-'+flavor,text)
   key='coach-'+sha([b,tag,flavor])[:18]
   if flavor=='summary':
    prev=next((k for k,r in old.items() if r['bv']==b and r['weapon']==w and r['kind'] in ('practice','coach-summary') and r['tip'].startswith(tag)),None)
    if prev:key=prev
   records[key]=card
   review[b]['published'].append(key)
  if b in short:
   compact=tag+'：'+how+'。'+alt+'。'
   if len(compact)<=65 and re.fullmatch('[一-龥a-zA-Z0-9，。、“”「」（）+]{8,65}',compact.replace('：','，')):
    short[b].update(tip=compact.replace('：','，'),titleOnly=False,practice=True)
 # Retain references and keys. Rank broad questions by deliberate topic priority.
 from ground39 import corroborate
 for b,entry in review.items():
  if entry['published']:continue
  result=corroborate(sources[b],read(O/(b+'.six')),read('profiles39.json'),sources)
  if result:
   entry['corroborates']=result
   for card in records.values():
    if card['topic']==result['topic'] and card['bv']==result['reference']:
     card.setdefault('support',[]).append(b)
 old.update(records)
 first={'盾3':'盾三盾冲','弓':'弓短蓄','矛2':'矛二暴雨','剑1':'剑一雷普','盾4':'盾四海投','炮3':'炮三狙击'}
 def order(x):
  if x.get('kind')=='coach-summary':return 0 if first.get(x['weapon'])==x.get('topic') else 1
  if x.get('kind')=='coach-alternative':return 2
  return 3
 ordered=dict(sorted(old.items(),key=lambda kv:order(kv[1])))
 bad=validate(ordered)
 if bad:
  if not isinstance(bad,list) or any(k in original_keys or k not in records for k in bad):
   raise ValueError('unattributed or existing card regression')
  videos={}
  for key in bad:
   card=records[key]
   videos.setdefault(card['bv'],set()).add(card['kind'])
  raise RejectedCoachCards(videos)
 save(O/'candidate.json',ordered);save(O/'short.json',short)
 stats=dict(reviewed=len(review),segments=count,missing=missing,profiles=len(records)//2,covered=sum(bool(r['published']) for r in review.values()),allCards=len(ordered),review=review)
 save(O/'summary.json',stats);print({k:v for k,v in stats.items() if k!='review'})
 return ordered,short
if __name__=='__main__':build()
