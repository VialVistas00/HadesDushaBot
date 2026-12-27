import sqlite3,json,re,collections,urllib.parse,hashlib,os
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]/'state/vision'
ROOT.mkdir(exist_ok=True,parents=True)
def images():
 db=sqlite3.connect((Path(os.environ['NERONET_HOME'])/'data/upper/messages.sqlite').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
 groups=collections.defaultdict(list)
 for seq,seg in db.execute("select sequence,segments_json from messages where scene='group' and peer=? and sequence between ? and ? order by sequence",(os.environ['HADES_GROUP'],int(os.environ['HADES_SEQ_FIRST']),int(os.environ['HADES_SEQ_LAST']))):
  for part in json.loads(seg):
   if part['type']!='image':continue
   x=part['data']; key=re.sub('[^a-f0-9]','',x['file'].split('.')[0].lower())
   groups[key if len(key)==32 else hashlib.sha256(x['file'].encode()).hexdigest()].append((seq,x))
 db.close()
 return groups
def index(groups):
 p=Path.home()/'Documents/Tencent Files'/os.environ['HADES_ACCOUNT']/'nt_qq/nt_data/Pic'
 found=collections.defaultdict(list)
 for folder in [*p.glob('*/Ori'),*p.glob('*/Thumb'),ROOT/'retrieved']:
  if not folder.exists():continue
  for f in folder.iterdir():
   key=f.stem.split('_')[0].lower()
   if key not in groups or not f.is_file():continue
   try:
    with Image.open(f) as im:
     w,h=im.size
     if w*h>60000000:continue
     im.load()
    found[key].append((folder.name!='Thumb',w*h,w,h,str(f)))
   except Exception:pass
 return {k:max(v) for k,v in found.items()}
if __name__=='__main__':
 g=images();idx=index(g);print(len(g),sum(map(len,g.values())),collections.Counter(len(k) for k in g))
 print(collections.Counter(str(v[0]) for v in idx.values()))
 print(collections.Counter((str(idx[k][0]) if k in idx else 'missing',v[0][1]['sub_type']) for k,v in g.items()))
 print(collections.Counter(urllib.parse.urlsplit(v[0][1]['url']).path.split('/')[1] for v in g.values()).most_common(4))
 print('landscape',sum(w/h>1.25 and w>420 for _,_,w,h,_ in idx.values()))
 (ROOT/'index.json').write_text(json.dumps(idx),encoding='utf8')
 if not (ROOT/'initial.json').exists(): (ROOT/'initial.json').write_text(json.dumps(idx),encoding='utf8')
