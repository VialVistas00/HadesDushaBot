"""Read local HUD icon metadata and compute shape descriptors in memory only."""
import re,sys,struct,collections,json
from pathlib import Path
from PIL import Image
import numpy as np
import lz4.block
from boon_train import *
import os
def steam_content(game):
 return Path(os.getenv('STEAM_COMMON','D:/Steam/steamapps/common'))/game/'Content'
CONTENT=steam_content('Hades')
RAW=(ROOT.parent/'hades-kb/raw/hades1')
def atlas(directory,requested):
 b=(directory/'GUI.pkg_manifest').read_bytes();entries=[];bytex=collections.defaultdict(dict)
 for m in re.finditer(rb'GUI\\[ -~]{4,}|(?:bin|\.\.\\Temp)\\Win\\Atlases\\[ -~]+',b):
  key=m[0].decode()
  if key.startswith(('bin','..')):
   for k,d in entries:bytex[key][k]=d
   entries=[]
  if key in requested:entries.append((key,struct.unpack('>8Iff',b[m.end():m.end()+40])))
 with (directory/'GUI.pkg').open('rb') as f:
  f.read(4)
  while True:
   header=f.read(5)
   if len(header)<5 or header[0]!=1:break
   d=lz4.block.decompress(f.read(int.from_bytes(header[1:],'big')),uncompressed_size=70*1024*1024)
   i=0
   while i<len(d)-5:
    if d[i]!=173:break
    n=d[i+1];name=d[i+2:i+2+n].decode();size=int.from_bytes(d[i+2+n:i+6+n],'big');offset=i+n+6
    i=offset+size
    if name not in bytex:continue
    fmt,w,h,levels,sz=struct.unpack_from('<5I',d,offset+10)
    if fmt==0:im=Image.frombytes('RGBA',(w,h),d[offset+30:offset+30+sz])
    elif fmt==28:im=Image.frombytes('RGBA',(w,h),d[offset+30:offset+30+sz],'bcn',7)
    elif fmt==6:im=Image.frombytes('RGBA',(w,h),d[offset+30:offset+30+sz],'bcn',3)
    else:raise ValueError(fmt)
    for k,(x,y,cw,ch,l,t,pw,ph,sx,sy) in bytex[name].items():
     if pw>500 or ph>500:continue
     icon=Image.new('RGB',(pw,ph))
     tile=im.crop((x,y,x+cw,y+ch)).convert('RGB')
     icon.paste(tile.resize((round(cw*sx),round(ch*sy))),(l,t))
     yield k,icon
def mapping():
 script=(RAW/'Scripts/TraitData.lua').read_text('utf8')
 anim=(CONTENT/'Game/Animations/GUIAnimations.sjson').read_text('utf8')
 names=(RAW/'Game/Text/zh-CN/HelpText.zh-CN.sjson').read_text('utf8')
 texts=dict(re.findall(r'Id = "(\w+)"\s+DisplayName = "([^"]+)"',names))
 files=dict(re.findall(r'Name = "([^"]+)_Small"[^{}]*?FilePath = "([^"]+)"',anim))
 files['Boon_Athena_01']=r'GUI\Screens\BoonIcons\Athena_01_Large'
 labels=collections.defaultdict(list)
 for m in re.finditer(r'^\t([\w]+)\s*=\s*\{(.*?)^\t\}',script,re.M|re.S):
  t=m[1];s=m[2]
  icon=re.search(r'^\s+Icon = "([^"]+)"',s,re.M)
  if not icon or not t in texts or icon[1] not in files:continue
  k=files[icon[1]]
  if not any(s in k for s in ('BoonIcons','WeaponIcons')):continue
  slot=(re.search('Slot = "(\\w+)"',s)or [None,None])[1]
  labels[k].append((t,texts[t],slot))
 return labels
CONTENT2=steam_content('Hades II')
RAW2=(ROOT.parent/'hades-kb/raw/hades2')
def mapping2():
 anim=(CONTENT2/'Game/Animations/GUI_Boons_VFX.sjson').read_text('utf8')
 data=(RAW2/'Game/Text/zh-CN/TraitText.zh-CN.sjson').read_text('utf8')
 texts=dict(re.findall(r'Id = "(\w+)"[^{}]*?DisplayName = "([^"]+)"',data))
 files=dict(re.findall(r'Name = "([^"]+)"[^{}]*?FilePath = "([^"]+)"',anim))
 labels=collections.defaultdict(list)
 for god in 'Zeus Poseidon Hera Ares Athena Artemis Aphrodite Apollo Hephaestus Demeter Hestia Hermes Dionysus Duo Staff Dagger Axe Lob Suit Torch'.split():
  script=(RAW2/f'Scripts/TraitData_{god}.lua').read_text('utf8')
  for m in re.finditer(r'^\t([\w]+)\s*=\s*\{(.*?)^\t\}',script,re.M|re.S):
   t=m[1];s=m[2]
   icon=re.search(r'^\s+Icon = "([^"]+)"',s,re.M)
   if not icon or not t in texts or icon[1] not in files:continue
   k=files.get(icon[1]+'_Small',files[icon[1]])
   if 'BoonIcons' not in k:continue
   if god in ('Staff','Dagger','Axe','Lob','Suit','Torch') and not icon[1].startswith('Hammer_'):continue
   slot=(re.search('Slot = "(\\w+)"',s)or [None,None])[1]
   labels[k].append((t,texts[t],slot))
 return labels
