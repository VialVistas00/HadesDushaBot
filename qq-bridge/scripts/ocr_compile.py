from pathlib import Path
import json,re
p=Path(__file__).resolve().parents[1]/'state/materials/ocr'
target=p.parent/'ocr.json'
entries=[]
def add(game,title,section,text,obsolete=False):
 assert not re.search(r'\d{5,}|https?|@|微信|QQ群|邮箱',str([title,section,text]))
 entries.append(dict(game=game,title=title,section=section,text=text,obsolete=obsolete))
for line in (p/'manual.txt').read_text('utf8').splitlines():
 if line:add(1,*line.split('|'))
for line in (p/'legacy.txt').read_text('utf8').splitlines():
 if line:add(1,'旧版配装图（过时）',*line.split('|'),True)
selected={
 5:'灭世风暴',6:'天雷地火',7:'湍流激电',8:'电流主宰',9:'浪漫火花',10:'弃后保王',14:'全族遭殃',15:'生死与共',16:'刚强勇毅',17:'送终之火',18:'自力更生',19:'家传珍宝',20:'灵魂伴侣',21:'黄金法则',22:'弃暗投明',23:'弃王保后',28:'樯倾楫摧',29:'巨浪滔天',30:'度假胜地',31:'自然选择',33:'撼地重锤',35:'海滩飞球',36:'灼人蒸汽',41:'冰冷贮藏',42:'严冬收割',43:'晴空骤雨',44:'室内温度',45:'蚀骨冰焰',49:'心满意足',53:'如芒在背',54:'技高一筹',55:'应接不暇',56:'才华横溢',57:'辉耀天灾',59:'凤凰涅槃',60:'阳光心态',61:'耀眼轰击',68:'拜倒裙下',69:'神魂颠倒',71:'轻柔爱抚',76:'燃烧欲望',82:'熔岩喷涌',83:'先利其器',85:'链式反应',94:'炙热熔融',95:'骤然熄灭',96:'野火燎原',97:'无火自燃',98:'焰火长明'}
def load(i):
 a=json.loads((p/f'doc-{i:03}.png.json').read_text('utf-8-sig'))
 return [(x['x'][0] if isinstance(x['x'],list) else x['x'],x['y'][0] if isinstance(x['y'],list) else x['y'], ''.join(x['t'].split())) for x in a]
for j,name in selected.items():
 groups=[];last=0
 for x,y,t in sorted(load(j),key=lambda x:x[1]):
  if x<1710 or y<220 or y>1200 or '列一' in t or '如下' in t or '如卞' in t:continue
  t=t.lstrip('陟》')
  t={'落花':'落花流水','福有双':'福有双至','光耀击':'光耀打击','喷涌环':'喷涌之环','烈日环':'烈日之环','绝情碎':'绝情碎心','明汇流':'明光汇流'}.get(t,t)
  if not re.fullmatch('[一-龥]{4}',t):raise ValueError((j,t))
  if y-last>80:groups.append([])
  groups[-1].append(t);last=y
 assert groups
 text='旧版图鉴中「'+name+'」的前置条件为'+'，并且'.join('、'.join(g)+('中任选一项' if len(g)>1 else '') for g in groups)+'。仅供旧版本查阅。'
 add(2,'哈迪斯二全祝福及前置（早期体验版）',name+' 祝福前置',text,True)
target.write_text(json.dumps(entries,ensure_ascii=False,indent=1),encoding='utf8')
print(len(entries),sum(not x['obsolete'] for x in entries))
