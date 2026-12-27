from pathlib import Path
import hashlib,json
from PIL import Image,ImageOps
p=Path("qq-bridge/state/materials/ocr")
seen={}
for f in sorted(Path("资料").rglob('*')):
 if f.suffix.lower() not in ('.jpg','.png') or "热度名人堂" in str(f) or "已过时" in str(f): continue
 key=hashlib.md5(f.read_bytes()).hexdigest()
 if key in seen:continue
 id=len(seen)
 im=Image.open(f).convert('RGB')
 w,h=im.size
 seen[key]=[id,f.name,w,h]
 for i in range(0,h,1910):
  img=im.crop((0,i,w,min(h,i+2000)))
  if img.height<90 and i:continue
  img.save(p/f'{id:02}-{i:05}.png',compress_level=1)
(p/'index.json').write_text(json.dumps(list(seen.values()),ensure_ascii=False),encoding='utf8')
