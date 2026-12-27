from pathlib import Path
from PIL import Image
p=Path('qq-bridge/state/materials/ocr')
for j,f in enumerate(sorted(Path('资料').glob('*已过时*/*.png'))):
 im=Image.open(f).convert('RGB')
 print(f.stem,im.size)
 if im.width>2300:im.thumbnail((2300,40000))
 for i in range(0,im.height,1850):
  im.crop((0,i,im.width,min(im.height,i+2000))).save(p/f'old-{f.stem}-{i:05}.png',compress_level=1)
