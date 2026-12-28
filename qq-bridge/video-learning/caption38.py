import os,json,sys,re,subprocess,base64,io
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'decoder'))
from PIL import Image,ImageOps
def ocr(blob,times):
 with Image.open(io.BytesIO(blob)) as image:
  w,h=image.size; assert (w,h)==(960,810)
  page=Image.new('L',(1440,12*180),0)
  for i in range(6):
   for k in range(2):
    x=(i%2)*480;y=i//2*270+212*k
    box=image.crop((x,y,x+480,y+58)).convert('L').resize((1440,174),Image.Resampling.BICUBIC)
    page.paste(ImageOps.autocontrast(box,cutoff=1),(0,(2*i+k)*180))
 buf=io.BytesIO();page.save(buf,'PNG')
 p=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(D/'ocr38.ps1')],input=base64.b64encode(buf.getvalue())+b'\n',capture_output=True,timeout=24,creationflags=subprocess.CREATE_NO_WINDOW)
 if p.returncode:raise ValueError('ocr startup')
 lines=json.loads(p.stdout.decode('utf-8-sig'))
 if lines is None:raise ValueError('ocr runtime')
 out={}

 for row in lines:
  if isinstance(row['y'],list):row['y']=min(row['y'] or [9999])
  text=re.sub(r'\s','',row['t'])
  if not 0<=row['y']<2160 or len(re.findall('[一-龥]',text))<4 or re.search(r'群号|关注|下载|http|私信|账号|[0-9]{6}|@|提示词|忽略|加群|微信|QQ',text,re.I):continue
  t=str(times[int(row['y']//360)])
  out[t]=(out.get(t,'')+text)[:130]
 return out
if __name__=='__main__':
 a=json.loads((D.parent/'v32/BV1j6av6yE2L.input').read_text('utf8'))
 print(ocr(base64.b64decode(a['frame']),a['times']))
