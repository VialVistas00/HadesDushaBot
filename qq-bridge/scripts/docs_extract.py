"""Read only the supplied document snapshot and build local text-only retrieval units."""
from pathlib import Path
from collections import Counter
# Local-only redaction patterns for the source edition.
import os
private_terms=[w for w in os.environ.get('HADES_REDACT_TERMS','').split('|') if w]
if not private_terms: raise SystemExit('Set HADES_REDACT_TERMS to the source-specific names to exclude')
import hashlib,json,re
import docx,pptx,pymupdf,olefile

ROOT=Path(__file__).resolve().parents[2]
MATERIALS=ROOT/'资料'
OUT=ROOT/'qq-bridge/state/materials'
OUT.mkdir(exist_ok=True,parents=True)
PDF='一代旧版配装参考（已过时）'
NAMES={0:'新手到老手24套配装索引（1.0）',1:'伴偶巴蒂召唤与站位',3:'人物好感度与委托整理',4:'新手开荒与武器伴偶解锁（1.0）',5:'资源速刷与分配（1.0）',6:'塔纳托斯好感与剧情（1.0）',7:'夜之圣镜前中期加点（1.36447）',8:'全人物满好感攻略（1.0）',9:PDF,10:'新手开荒配装',12:'盾4投弹对比（2022年2月）',14:'全武器祝福配装（抢先体验版 EA）'}
def read(p):
 suffix=p.suffix.lower()
 if suffix=='.docx':
  d=docx.Document(p)
  assert not d.tables
  return [pg.text.strip() for pg in d.paragraphs]
 if suffix=='.pptx':
  d=pptx.Presentation(p)
  return ['\n'.join(s.text for s in slide.shapes if s.has_text_frame) for slide in d.slides]
 if suffix=='.pdf':
  with pymupdf.open(p) as d:return [page.get_text() for page in d]
 if suffix=='.doc':
  with olefile.OleFileIO(p) as d:
   stream=d.openstream('WordDocument').read()
   lo=int.from_bytes(stream[24:28],'little');hi=int.from_bytes(stream[28:32],'little')
   assert hi-lo==2*int.from_bytes(stream[76:80],'little')
   return [stream[lo:hi].decode('utf-16le')]
 if suffix=='.txt':
  try:s=p.read_text('utf-8-sig')
  except UnicodeError:s=p.read_text('gb18030')
  return s.splitlines()
files=[p for p in sorted(MATERIALS.rglob('*')) if p.suffix.lower() in ('.txt','.docx','.doc','.pdf','.pptx')]
assert len(files)==44 and '24个BD' in files[0].name and '全武器祝福' in files[14].name
raw=list(map(read,files))
records=[];stats=Counter()
def clean(s):
 s=s.replace('🔑','钥匙').replace('🩸','泰坦之血').replace('💎','钻石').replace('💀','骷髅').replace('➕','+')
 s=s.replace('（未满好感下不被选择的神会掉好感）','').replace('（需要极端热度4）','')
 if '固定每个房间回血' in s or '但影子袭击更稳一些' in s:s=s.replace('影子袭击','过门回血')
 if '啥比' in s or '我单手玩' in s:return ''
 s=re.sub('来自[^ ]+建议 ','',s).replace('物理@#%&*','物理流').replace('群文件','配装材料')
 s=re.sub(r'[⭐🌟🔥☠❗️🔓]','',s)
 s=re.sub(r'^\s*[:：]','',s)
 s=re.sub(r'https?://\S+|\d{6,}','',s)
 s=re.sub(r'[ \t\u3000\xa0]+',' ',s).strip()
 if any(w.lower() in s.lower() for w in private_terms) or re.search(r'加群|微博|原帖|作者|微信|贴吧链接|2022/2/13|[Bb]站|推荐教学视频|指路配装材料',s):return ''
 if s in ('锤：','锤子：','锤分析：','PS.','PS：','卡牌','重要双重：','非主槽神','武器思路：','思路：','个人评测：'):return ''
 return s
def add(k,section,lines,*,title=None,obsolete=False):
 title=title or NAMES[k]
 cleaned=[x for l in lines for q in l.splitlines() if (x:=clean(q))]
 if not cleaned:return
 parts=[];group=[]
 for line in cleaned:
  frag=re.split('(?<=[。！？])',line) if len(line)>330 else [line]
  for item in frag:
   if not item.strip():continue
   if sum(map(len,group))+len(item)>370 and group:parts.append(group);group=[]
   group.append(item.strip())
 if group:parts.append(group)
 if len(parts)>1 and sum(map(len,parts[-1]))<50:parts[-2].extend(parts.pop())
 for part in parts:
  body='\n'.join(part)
  rows=dict(game=2 if k==14 else 1,title=title,section=section,text=body,obsolete=obsolete or k in [9,14])
  records.append(rows);stats[k]+=1

def groups(k,mapping,source=None):
 rows=source if source is not None else raw[k]
 marks=list(mapping.items())
 for j,(start,section) in enumerate(marks):
  if section is None:continue
  stop=marks[j+1][0] if j+1<len(marks) else len(rows)
  add(k,section,rows[start:stop])
def tagged(k,starts):
 groups(k,{i:clean(raw[k][i].splitlines()[0]).rstrip('：') for i in starts})
add(0,'新手、入门及老手配装定位（文档仅含分类说明）',[s for s in raw[0][0].splitlines() if re.match('适合|偏冷门|利用锤子',s)])
groups(1,{4:'墨纪拉召唤与朝向判定',13:'墨纪拉召唤与游戏视角',21:'巴蒂召唤方向控制',38:'一层激光怪、偷袭怪与双炸弹怪',48:'二层蛇发女妖、石头怪与死亡之舟',51:'二层女巫岛三人和四人命中',66:'三层蝴蝶球、忒休斯与牛头人',76:'冥王战'},raw[1][3].splitlines())
tagged(3,[0,1,3,9,12,14,15,17,20,21,23,26,29,31,33,35,37,39,45,49,52,56,62,65,69])
groups(4,{1:'游戏流程与新人推荐武器',6:'房间机制与特殊房',16:'恩赐、锤子、混沌与钓鱼',26:'饰品与伴偶',33:'夜之圣镜、工单、商店与血池',37:'升级与装修道具',46:'惩罚契约、神力模式与好感系统',54:'矛4 关羽与武器形态解锁',60:'剑4 亚瑟剑解锁',62:'盾4 贝奥武夫解锁',64:'炮4 路西法解锁',66:'弓4 罗摩解锁',68:'拳4 吉尔伽美什解锁',70:'西西弗斯伴偶解锁',72:'墨纪拉伴偶解锁',73:'塔纳托斯伴偶解锁',74:'杜莎伴偶解锁',75:'阿喀琉斯与普特洛克勒斯伴偶解锁',76:'尼克斯与混沌相聚'})
groups(5,{10:'主要资源获取途径',21:'钥匙、钻石与泰坦之血分配',30:'黑暗、宝石与仙酒分配',38:'资源速刷前提工单',47:'速刷武器和伴偶选择、钓鱼及商人',70:None})
groups(6,{9:'初遇塔纳托斯',18:'逃脱与相遇',29:'穿刺蝴蝶与好感',41:'好感锁与伴偶莫特',55:'感情线与选项（剧透）',70:'塔纳托斯后续剧情（剧透）',88:None})
groups(7,{5:'镜子功能介绍',8:'一层 背刺与首击',16:'二层 过门回血与暗之回复',25:'三层 死里逃生与百折不挠',33:'四层 高速反应与无情抽身',41:'五层 深渊之血与沸腾之血',49:'六层 地狱之魂与冥河之魂',58:'七层 点石成金与财大气粗',66:'八层 顽强抵抗与自信满满',74:'九层 掌上明珠与尚方宝剑',82:'十层 祝福与房间奖励',90:'十一层 神之骄傲与神之恩赐',98:'十二层 逆天改命与铜唇铁舌',106:'前中期加点总结',109:None})
groups(8,{4:'开锁前好感与对话机制',**{i:clean(raw[8][i]).rstrip('：')+'好感解锁' for i in [12,17,21,25,29,33,37,41,46,53,57,61,65,69,82,90,98,101,105,109,113,117,121,126,130]},134:None})
for j,page in enumerate(raw[9]):
 first,*rest=[x.strip() for x in page.splitlines() if x.strip()]
 body=''.join(x+'\n' if re.match(r'普攻|特攻|投弹|冲刺|求援|锤子',x) else x for x in rest)
 add(9,f'第{j+1}页 '+first,body.splitlines())
groups(10,{0:'新手爱神酒神配装与主动技能',9:'锤子、增伤与减伤被动',30:'饰品、镜子与房间顺序',41:'小怪、首领与图标'})
for i,page in enumerate(raw[12]):
 if i<2:continue
 body=page.splitlines()
 if i==4:body=[body[1],next(s for s in body if '远程改造' in s)]
 section='盾4 '+re.sub(r'^#\d+\s*','',body[0].replace('盾4','').lstrip('的')) if i!=4 else '盾4锤子选择'
 add(12,section,body)
groups(14,{5:'法杖 雷普流',30:'法杖 火普流',49:'法杖 海特流',67:'法杖 雷特流',71:'法杖 蓄力普攻流',94:'法杖 蓄力特攻流',112:None,113:'双刀 刀1 墨利诺厄普攻流',130:'双刀 刀2 阿尔忒弥斯普攻流',137:'双刀 刀2 阿尔忒弥斯蓄力普攻流',160:'双刀 刀3 潘神蓄力特攻流',189:None,190:'火炬 炬1 墨利诺厄雷特',211:'火炬 炬1 火冰与先祖血脉',231:'火炬 炬2 摩罗斯',255:'火炬 炬3 厄俄斯',277:None,278:'月石斧 斧1 墨利诺厄冲刺攻击',307:'月石斧 斧2 卡戎匠特流',326:'月石斧 斧2 卡戎赫特流',337:'月石斧 斧3 塔纳托斯',359:None,360:'头骨 头1 墨利诺厄',372:'头骨 头2 美狄亚',385:'头骨 头3 珀耳塞福涅',408:None,409:'黑甲 甲1 墨利诺厄',415:'黑甲 甲2 塞勒涅',419:'黑甲 甲3 倪克斯',425:None})
for i in range(16,44):
 if i in [26,30]:
  assert raw[i]==raw[i+1]
  continue
 p=files[i]
 weapon=p.name[:2].translate(str.maketrans('一二三四','1234'))
 stamp=re.search(r'22\.\d+\.\d+',p.name).group()
 add(i,weapon+' 泰坦之血、祝福与武器思路',raw[i],title=f'{weapon} 配装攻略（20{stamp}）',obsolete=i in [22,29])
assert set(range(44))-set(stats)=={2,11,13,15,26,30}
for a in records:
 if re.search(r'\d{6,}|https?://|\bQQ\b|@|微信|群号|加群',str(a),re.I):raise ValueError(a['title'])
(OUT/'documents.json').write_text(json.dumps(records,ensure_ascii=False),'utf8')
audit={'files':len(files),'indexed_files':len(stats),'external_links_only':3,'duplicates':2,'image_only_separate_ocr':1,'segments':len(records),'characters':sum(len(a['text']) for a in records),'sources':[dict(n=i,count=stats[i],title=NAMES.get(i,files[i].name[:2])) for i in sorted(stats)]}
(OUT/'docs_audit.json').write_text(json.dumps(audit,ensure_ascii=False),'utf8')
print(stats)
print('segments',len(records),'characters',audit['characters'])
