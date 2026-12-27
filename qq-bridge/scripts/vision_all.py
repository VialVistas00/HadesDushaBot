from vision_analyze import *
from PIL import ImageDraw
ini=sorted(json.loads((ROOT/'initial.json').read_text()))
g=images();mapping={k:(ini.index(k) if k in ini else 1000+i) for i,k in enumerate(sorted(g))}
seen=json.loads((ROOT/'seen.json').read_text())
cache=json.loads((ROOT/'scores.json').read_text())
a=sorted([(max(s[1],s[2],s[3],s[4]),mapping[k],s[0]) for k,s in cache.items() if mapping[k] not in seen],reverse=True)
if sys.argv[1]=='top':a=a[:200]
else:a=a[200:]
w=94;h=66;cols=14
out=Image.new('RGB',(w*cols,h*((len(a)+cols-1)//cols)));d=ImageDraw.Draw(out)
for j,(_,i,f) in enumerate(a):
 with Image.open(f) as im:
  im.draft('RGB',(w,h));im.thumbnail((w,h-13));x=j%cols*w;y=j//cols*h;out.paste(im,(x,y));d.text((x,y+h-13),str(i))
out.save(ROOT/'contact.jpg',quality=87)
print((ROOT/'contact.jpg').resolve())
