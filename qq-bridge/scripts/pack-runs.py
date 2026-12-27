"""Create the V2.5 anonymous pack from manually cross-checked local vision results."""
from vision_index import ROOT,images,json,collections
import re,zipfile,hashlib
vl=json.loads((ROOT/'vl.json').read_text('utf8'));g=sorted(images())
ini=sorted(json.loads((ROOT/'initial.json').read_text()))
def values(name):
 out={}
 for l in (ROOT/name).read_text('utf8').splitlines():
  if not l or l.startswith('#'):continue
  ids,text=l.split('|')
  for i in ids.split(','):
   if i in out:raise ValueError(i)
   out[i]=text
 return out
pacts=values('pacts.txt');mirror=values('mirror.txt')
allids=set();runs=[];lookup={}
for line in (ROOT/'verified.txt').read_text('utf8').splitlines():
 if not line:continue
 nums,game,level,time,weapon,aspect,boons=line.split('|')
 ids=nums.split(',');i=ids[0]
 for n in ids:
  assert n not in allids
  allids.add(n);x=int(n);k=ini[x] if x<1000 else g[x-1000]
  if not vl.get(k,{}).get('detail'):raise ValueError('No VL result for '+n)
 if time and not re.fullmatch(r'\d{1,3}:[0-5]\d\.\d\d',time):raise ValueError(time)
 assert game in ('1','2') and (not level or 0<=int(level)<=100)
 if game=='2':weapon=''
 if not any([time,weapon,boons,level]):continue
 if i=='291':continue
 entry=dict(game=int(game),level=int(level) if level else None,time=time,weapon=weapon,aspect=aspect,boons=boons,pact=pacts.get(i,''),mirror=mirror.get(i,''))
 if re.search(r'[@#<>\[\]/\\]|\d{5}|https?:|微信|昵称|密码|指令|群号|QQ',' '.join(map(str,entry.values()))):raise ValueError(i)
 runs.append(entry);lookup[len(runs)]=ids
assert not (set(pacts)|set(mirror))-allids
(ROOT/'review-links.json').write_text(json.dumps(lookup))
b=json.dumps({'schema':25,'runs':runs},ensure_ascii=False).encode()
with zipfile.ZipFile(ROOT/'runs.zip','w',zipfile.ZIP_DEFLATED) as z:z.writestr('runs.json',b)
(ROOT/'runs.json').write_bytes(b)
print(hashlib.sha256(b).hexdigest(),len(vl),len(allids),len(runs),collections.Counter(x['game'] for x in runs))
print({s:sum(bool(x[s]) if s!='level' else x[s]!=None for x in runs) for s in runs[0]})
print([(x['weapon'],x['level'],x['time']) for x in runs if x['level']==64])
