"""Reproduce compact V3.1 Arcana/Fear descriptors from the private review index.
No screenshot pixels, file paths or comments are exported. Use Python -B.
"""
import sys,json
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'src'))
import vow_icons as v
ROOT=BASE/'state/revision'
index=json.loads((ROOT/'pact-image-index.LOCAL.json').read_text('utf8'))
by_id={x['alias']:x for x in index}
truth={48:25,1923:25,226:25,280:30,287:20,1500:16,1577:30,1761:28,1902:23,2455:30,
       2464:25,3203:30,3380:30,3882:25,4242:25,4455:25,1772:30,2952:26,3261:28,4860:30,276:30}
# Entries #48 and #1923 are one run. Keep both on the training side.
train=[48,1923,287,1500,1577,1761,1902,2952,226,276]
def read(i):
 with Image.open(by_id[i]['path']) as im:return np.array(im.convert('RGB'))
def patch(i):
 frame=v._view(read(i))
 x=277 if i in (287,1500,1902,3261) else 222
 y=frame[1]-974+(30 if i in (1772,276) else 0)
 return frame,x,y
def rounded(z):return np.array(z,dtype=float).round(4).tolist()
def make():
 hands=[];golds=[];skulls=[];title=[];cost=defaultdict(list);difficulty=defaultdict(list)
 def add(bucket,key,value):
  if value is not None:bucket[str(key)].append(rounded(value))
 for i in train:
  frame,x,y=patch(i)
  if i in (48,287,1500,1761,226):
   title.append(rounded(v._title(frame)))
  if i==1923:
   vow=[[rounded(t) for t in pair] for pair in v._vows(frame)]
   assert min(sum(t) for pair in vow for t in pair)>2
  if i!=1923:
   hands.append(v._icon(frame,x,y,'arcana'));golds.append(v._icon(frame,x-110,y,'gold'))
   add(cost,truth[i],v._value(frame,x,y))
  if x==222 and i!=1923:
   skulls.append(v._icon(frame,x+110,y,'fear'))
   add(difficulty,by_id[i]['level'],v._value(frame,x+110,y))
 # Extra fear-digit exemplars are read from the same font in cost tabs,
 # never used as evidence that the fear value equals the equipped cost.
 for n,refs in cost.items():
  if n in ('20','16','25','23','26','30'):difficulty[n].extend(refs)
 return dict(schema=2,title=title,hand=rounded(np.median(hands,axis=0)),
             gold=rounded(np.median(golds,axis=0)),skull=rounded(np.median(skulls,axis=0)),
             cost=cost,difficulty=difficulty,vows=vow)

if __name__=='__main__':
 model=make()
 for i,row in by_id.items():
  if row['game']!=2:continue
  out=v.recognize(read(i),model)
  print(i,'T' if i in train else 'H',truth.get(i),out['arcana'],row['level'],out['fear'],out['layout'],bool(out['pact']))
