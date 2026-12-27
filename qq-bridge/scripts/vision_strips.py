from vision_analyze import *
from PIL import ImageDraw
g=images();base=json.loads((ROOT/'initial.json').read_text());ini=sorted(base)
mapping={k:(ini.index(k) if k in ini else 1000+i) for i,k in enumerate(sorted(g))}
idx={**base,**{f.stem:[str(f)] for f in (ROOT/'retrieved').glob('*.img')}}
ids={mapping[k]:k for k in idx}
records=[l.split('|') for l in (ROOT/'verified.txt').read_text('utf8').splitlines() if l]
a=[int(v[0].split(',')[0]) for v in records if v[1]=='1']
if sys.argv[1:]:a=list(map(int,sys.argv[1:]))
out=Image.new('RGB',(970,len(a)*100));d=ImageDraw.Draw(out)
for j,i in enumerate(a):
 with Image.open(idx[ids[i]][-1]) as im:
  im=trim(im)
  im=im.crop((0,0,im.width*.68,im.height*.18));im.thumbnail((918,99))
  out.paste(im,(50,j*100));d.text((2,j*100+12),str(i))
out.save(ROOT/'contact.jpg',quality=96);print((ROOT/'contact.jpg').resolve())
