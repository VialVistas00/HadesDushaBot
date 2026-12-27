"""Build an anonymous, explicitly reviewed hall package; restrict identifiers to local audit data."""
from hall_util import *
from collections import Counter
from unicodedata import normalize
times=(root/'hall_times.txt').read_text().split()
boons=(root/'hall_boons.txt').read_text('utf8').splitlines()
vl=json.loads((root/'hall_vl.json').read_text('utf8'))
history=json.loads((root.parent/'vision/runs.json').read_text('utf8'))['runs']
assert len(pics)==len(vl)==len(times)==len(boons)==296
names={'剑':['扎格列欧斯','涅墨西斯','波塞冬','亚瑟'],'弓':['扎格列欧斯','喀戎','赫拉','罗摩'],'盾':['扎格列欧斯','卡俄斯','宙斯','贝奥武夫'],'拳':['扎格列欧斯','塔罗斯','得墨忒尔','吉尔伽美什'],'矛':['扎格列欧斯','阿喀琉斯','哈迪斯','关羽'],'炮':['扎格列欧斯','厄里斯','赫斯提亚','路西法']}
fix={8:'',207:'185333',287:'241820',289:'254846',295:''}
pacts={260:'极端措施4、敌速+40%、封镜12、蓝心2、减选2、每区5分钟',207:'极端措施4、敌速+40%、蓝心1、减选1、每区5分钟',287:'极端措施3、敌速+40%、蓝心1、减选1、每区7分钟'}
mirrors={260:'封镜12，镜子天赋全部禁用',207:'百折不挠、额外冲刺、额外血石2、初始金币100、生命+50',287:'百折不挠、额外冲刺、额外血石2、初始金币100、生命+50'}
runs=[];enrich=[];hashes={};audit=[];dups={};sequences=set()
for i,p in enumerate(pics):
 title=normalize('NFKC',p.stem).lower().replace('关刀','矛4')
 key=hashlib.sha256(p.read_bytes()).hexdigest()
 if key in hashes:
  dups[i]=hashes[key];continue
 hashes[key]=i
 if i in (2,187,244):
  assert vl[str(i)].strip().startswith('无')
  continue
 weapon=re.search(r'[剑弓盾拳矛炮][一二三四1234]',title)[0].translate(str.maketrans('一二三四','1234'))
 level=int(re.search(r'[4-6]\d热',title)[0][:2]) if re.search(r'[4-6]\d热',title) else {4:50,162:56,222:55,255:50,256:50,258:53}[i]
 seed='unseeded' if 'uns' in title else 'seeded' if 'seed' in title else ''
 aspect=names[weapon[0]][int(weapon[1])-1]+'形态'
 t=fix.get(i,times[i])
 timecode=(t[:2]+':'+t[2:4]+'.'+t[4:]) if t else ''
 assert not timecode or re.fullmatch(r'\d\d:[0-5]\d\.\d\d',timecode)
 assert re.fullmatch(r'[一-龥0-9、]+',boons[i]) and not re.search(r'\d{3}',boons[i])
 rec=dict(game=1,level=level,time=timecode,weapon=weapon,aspect=aspect,boons=boons[i],pact=pacts.get(i,''),mirror=mirrors.get(i,''),seed=seed)
 if timecode:
  assert (timecode,level) not in sequences
  sequences.add((timecode,level))
 old=[x for x in history if x['game']==1 and x['time']==timecode and timecode and x['level']==level]
 if old:
  assert len(old)==1 and old[0]['weapon'] in ('',weapon)
  enrich.append(rec)
 else:runs.append(rec)
 audit.append({'idx':i,'destination':'enrich' if old else 'runs','position':len(enrich if old else runs)-1,'vl_time':bool(timecode and t in re.sub(r'\D','',vl[str(i)]))})
summary=dict(files=len(pics),vl=len(vl),not_clear=[2,187,244],exact_duplicate=dups,reviewed=len(audit),new=len(runs),previous=len(enrich),timed=sum(bool(x['time']) for x in runs+enrich),vl_time_matches=sum(x['vl_time'] for x in audit),rec_by_seed=Counter(x['seed'] or 'unknown' for x in runs+enrich),weapon=Counter(x['weapon'] for x in runs+enrich),level=Counter(x['level'] for x in runs+enrich),mirror=sum(bool(x['mirror']) for x in runs+enrich),pact=sum(bool(x['pact']) for x in runs+enrich))
assert len(runs)==291 and len(enrich)==1
def save(n,x):
 p=root/n;tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False),'utf8');tmp.replace(p)
save('hall.json',dict(schema=25,runs=runs,enrich=enrich))
save('hall_audit.json',dict(summary=summary,links=audit))
print(summary)
