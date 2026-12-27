from vision_analyze import *
g=images()
base=json.loads((ROOT/'initial.json').read_text())
ini=sorted(base)
mapping={k:(ini.index(k) if k in ini else 1000+i) for i,k in enumerate(sorted(g))}
idx={**base,**{f.stem:[str(f)] for f in (ROOT/'retrieved').glob('*.img')}}
from PIL import ImageDraw
ids={mapping[k]:k for k in idx}
vl=json.loads((ROOT/'vl.json').read_text('utf8'))
if sys.argv[1]=='thumb':
 a=json.loads((ROOT/'pick.json').read_text())
 past=ROOT/'seen.json'
 seen=json.loads(past.read_text()) if past.exists() else []
 a=[i for i in a if i not in seen]
 if not a:print('empty');quit()
 save(past,seen+a)
 w=155;h=99;cols=7
elif sys.argv[1]=='rest':
 a=[mapping[k] for k,v in vl.items() if 'detail'in v and mapping[k] not in json.loads((ROOT/'seen.json').read_text())]
 w=155;h=99;cols=7
else:
 a=list(map(int,sys.argv[1:]));w=570;h=325;cols=2
if not a:print('empty');quit()
out=Image.new('RGB',(w*cols,h*((len(a)+cols-1)//cols)))
d=ImageDraw.Draw(out)
for j,i in enumerate(a):
 k=ids[i]
 with Image.open(idx[k][-1]) as im:
  im=trim(im);im.thumbnail((w,h-13));x=j%cols*w;y=j//cols*h
  out.paste(im,(x,y));d.text((x,y+h-13),str(i)+' '+vl.get(k,{}).get('label','')[:1])
out.save(ROOT/'contact.jpg',quality=93)
print((ROOT/'contact.jpg').resolve())
