"""Resolve Chinese Hades I tray labels from a local Content directory.

This is deliberately a read-only parser for flat strings and the table shapes
used in this version. It never executes Lua. Keep per-step line numbers so a
changed game snapshot can be reviewed without exporting image data.
"""
from pathlib import Path
from collections import Counter, defaultdict
import re, bisect

TRAITS='Scripts/TraitData.lua'
ANIM='Game/Animations/GUIAnimations.sjson'
ZH='Game/Text/zh-CN/HelpText.zh-CN.sjson'
LOOT='Scripts/LootData.lua'
DROPS='Scripts/ConsumableData.lua'

def blank(m):
 return re.sub(r'[^\n]',' ',m[0])

def lua(s):
 # Preserve strings (VO lines occasionally contain --).
 return re.sub(r'"(?:[^"\\]|\\.)*"|--\[\[.*?\]\]|--[^\n]*',
      lambda m:blank(m) if m[0].startswith('--') else m[0],s,flags=re.S)

def depth_mask(s):
 return re.sub(r'"(?:[^"\\]|\\.)*"',blank,s)

def entries(s,root):
 """Yield (ID, body, start line) by brace depth, not indentation style."""
 clean=depth_mask(s)
 start=re.search(r'^'+re.escape(root)+r'\s*=\s*\{',clean,re.M)
 if not start:raise ValueError('Missing table '+root)
 depth=1;head=None
 for match in re.compile(r'(?:([A-Za-z_]\w*)\s*=\s*)?\{|\}').finditer(clean,start.end()):
  if match[0]=='}':
   depth-=1
   if depth==1 and head:
    yield head[1],s[head.end():match.start()],s.count('\n',0,head.start())+1
    head=None
   if not depth:return
  else:
   if depth==1:head=match if match[1] else None
   depth+=1
 raise ValueError('Unbalanced table '+root)

def plain(body):
 # Ignore nested slots, animation overrides and dependency-specific fields.
 chars=list(body);depth=0
 for m in re.finditer(r'[{}]',depth_mask(body)):
  if m[0]=='{':
   if depth==0:start=m.start()
   depth+=1
  else:
   depth-=1
   if not depth:
    chars[start:m.end()]=re.sub(r'[^\n]',' ',body[start:m.end()])
 return ''.join(chars)

def sjson(data,key):
 data=re.sub(r'/\*.*?\*/|^[ \t]*//[^\n]*',blank,data,flags=re.M|re.S)
 pos=list(re.finditer(r'^[ \t]*'+key+r'\s*=\s*"([^"]+)"',data,re.M))
 nl=[m.start() for m in re.finditer('\n',data)]
 out={}
 for i,m in enumerate(pos):
  b=data[m.start():pos[i+1].start() if i<len(pos)-1 else len(data)]
  row={'line':bisect.bisect_left(nl,m.start())+1}
  for prop in ('DisplayName','InheritFrom','FilePath'):
   val=re.search(r'^[ \t]*'+prop+r'\s*=\s*"([^"]+)"',b,re.M)
   if val:
    row[prop]=val[1]
    row[prop+'Line']=row['line']+b.count('\n',0,val.start())
  out[m[1]]=row
 return out

def resolve(data,key,field):
 chain=[]
 while key and key in data and key not in chain:
  chain.append(key);row=data[key]
  if field in row:return row[field],chain,row[field+'Line']
  key=row.get('InheritFrom')
 return None,chain,None

def local_map(content):
 def read(fn):return (content/fn).read_text('utf-8-sig')
 tr=lua(read(TRAITS));loot=lua(read(LOOT));drops=lua(read(DROPS))
 zh=sjson(read(ZH),'Id');ani=sjson(read(ANIM),'Name')
 lines=tr.splitlines()
 td={}
 for t,b,line in entries(tr,'TraitData'):
  simple=plain(b)
  row={'line':line}
  for k in ('Icon','Slot'):
   m=re.search(r'^[ \t]*'+k+r'\s*=\s*"([^"]+)"',simple,re.M)
   if m:
    row[k]=m[1];row[k+'Line']=line+b.count('\n',0,m.start())+int('{' not in lines[line-1])
  parent=re.search(r'^[ \t]*InheritFrom\s*=\s*\{\s*"([^"]+)"',b,re.M)
  if parent:row['InheritFrom']=parent[1]
  td[t]=row
 active=defaultdict(list)
 for source,b,line in entries(loot,'LootData'):
  if not source.endswith('Upgrade'):continue
  for field in ['Traits','WeaponUpgrades','LinkedUpgrades']:
   m=re.search(r'^[ \t]*'+field+r'\s*=\s*\{',b,re.M)
   if not m:continue
   if field=='LinkedUpgrades':
    for t,_,_ in entries(b[m.start():].lstrip(),field):
     active[t].append(source)
   else:
    for t in re.findall(r'"(\w+)"',b[m.end():b.index('}',m.end())]):
     active[t].append(source)
 for t in re.findall(r'TraitName\s*=\s*"(\w+)"',drops):
  active[t].append('Consumables')
 # HarvestBoonDrop uses a custom grant path via the room-count controller.
 if 'TraitData.HarvestBoonTrait.' in drops:active['HarvestBoonTrait'].append('HarvestBoonDrop')
 by_file=defaultdict(list)
 for t,row in td.items():
  icon,icon_chain,iline=resolve(td,t,'Icon')
  if not icon:continue
  slot,_,_=resolve(td,t,'Slot')
  texture,anim_chain,aline=resolve(ani,icon+'_Small','FilePath')
  if not texture or not any(kind in texture for kind in ('BoonIcons','WeaponIcons')):continue
  name,name_chain,nline=resolve(zh,t,'DisplayName')
  if not name or not re.fullmatch(r'[一-龥]{2,9}',name):continue
  by_file[texture].append(dict(trait=t,slot=slot,name=name,icon=icon,traitLine=row['line'],
     iconChain=icon_chain,iconLine=iline,animationChain=anim_chain,animationLine=aline,
     localizationChain=name_chain,localizationLine=nline,sources=sorted(set(active.get(t,[])))))
 return by_file,td,active
