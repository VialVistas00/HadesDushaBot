from pathlib import Path
from PIL import Image,ImageOps
p=Path("qq-bridge/state/materials/ocr")
for f in p.glob('[0-9][0-9]-*.png'):
 i=int(f.name.split('-')[0]);im=Image.open(f).convert('L')
 if i==3: im=im.point(lambda x:255 if x<177 else 0)
 elif i<=2: continue
 elif i<=6:continue
 elif i<=12:im=im.resize((int(im.width*1.3),int(im.height*1.3)))
 elif i<=18:im=im.resize((int(im.width*1.22),int(im.height*1.22)))
 else:continue
 im.save(p/('fix'+f.name))
