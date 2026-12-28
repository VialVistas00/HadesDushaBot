"""Offline extraction only. Store no source images or identities in the model."""
from pathlib import Path
import sys,re,json,collections
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'state/revision/boon'
OUT.mkdir(exist_ok=True,parents=True)
M=ROOT/'state/materials'
V=ROOT/'state/vision'
def read(p):return json.loads(p.read_text('utf-8-sig'))
paths=sorted(p for p in (ROOT.parent/'资料/热度名人堂').rglob('*') if p.suffix.lower() in ('.png','.jpg','.jpeg'))
boons=(M/'hall_boons.txt').read_text('utf8').splitlines()
audit=read(M/'hall_audit.json')['links']
ids=[item['idx'] for item in audit if item['destination']=='runs' and item['idx']%5!=2]
hold=[item['idx'] for item in audit if item['destination']=='runs' and item['idx']%5==2]
def tags(i):
 return {re.sub(r'\d+级','',t) for t in boons[i].split('、') if t not in ('-','弃用','')}
def cropped(i):
 with Image.open(paths[i]) as im:
  w,h=im.size
  aw=min(w,h*16/9);ah=min(h,w*9/16)
  x=(w-aw)/2;y=(h-ah)/2
  return np.array(im.convert('RGB').crop((x,y,x+aw*.43,y+ah)).resize((826,1080),Image.Resampling.BILINEAR))
def history():
 ini=sorted(read(V/'initial.json'))
 full=sorted(set(ini)|set(read(V/'fetch-results.json')))
 vl=read(V/'vl.json')
 for line in (V/'verified.txt').read_text('utf8').splitlines():
  ident,game,lv,time,w,aspect,label=line.split('|')
  for i in map(int,ident.split(',')):
   k=ini[i] if i<1000 else full[i-1000]
   src=Path(vl[k]['file'])
   if src.is_file():
    yield i,int(game),lv,time,src,{re.sub(r'\d+级','',s)for s in label.split('、')if s}
