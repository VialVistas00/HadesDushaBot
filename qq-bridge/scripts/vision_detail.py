from vision_analyze import *
from PIL import ImageDraw
g=sorted(images());ini=sorted(json.loads((ROOT/'initial.json').read_text()))
vl=json.loads((ROOT/'vl.json').read_text('utf8'))
ids=list(map(int,sys.argv[1:]));out=Image.new('RGB',(900,225*((len(ids)+2)//3)))
for j,i in enumerate(ids):
 f=vl[ini[i] if i<1000 else g[i-1000]]['file'];im=trim(Image.open(f));w,h=im.size
 im=im.crop((w*.65,0,w,h*.41));im.thumbnail((300,207));x=j%3*300;y=j//3*225;out.paste(im,(x,y));ImageDraw.Draw(out).text((x,y+205),str(i))
out.save(ROOT/'contact.jpg',quality=96);print((ROOT/'contact.jpg').resolve())
