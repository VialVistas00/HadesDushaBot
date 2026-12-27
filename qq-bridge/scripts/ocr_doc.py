from pathlib import Path
import re
from PIL import Image,ImageOps
base=Path('qq-bridge/state/materials')
for f in sorted((base/'doc_images').glob('image*')):
 index=int(re.search(r'\d+',f.stem).group(0))
 im=Image.open(f).convert('L')
 if im.size==(1266,953):
  im=im.crop((0,120,1230,855))
 if im.width==1920:
  im.save(base/'ocr'/f'doc-{index:03}.png');continue
 left=im.crop((0,0,803,im.height)).point(lambda x:max(0,min(255,315-2*x)))
 im.paste(left)
 right=im.crop((825,0,im.width,im.height)).point(lambda x:max(0,min(255,(x-71)*10)) if x<175 else 0)
 im.paste(right,(825,0))
 im.resize((im.width*2,im.height*2)).save(base/'ocr'/f'doc-{index:03}.png',compress_level=1)
