from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json,re,time,sys,os
src=Path('资料/热度名人堂')
root=Path(__file__).resolve().parents[1]/'state/materials'
root.mkdir(exist_ok=True,parents=True)
pics=sorted(x for x in src.rglob('*') if x.is_file() and x.suffix.lower() in ('.png','.jpg','.jpeg'))
def collage(ids,wide=4,scale=350,mode=0):
 cw=scale;ch=round(cw*0.59) if mode==0 else 154 if mode==1 else 112
 canvas=Image.new('RGB',(cw*wide,ch*((len(ids)+wide-1)//wide)))
 draw=ImageDraw.Draw(canvas)
 for j,i in enumerate(ids):
  with Image.open(pics[i]) as im:
   if mode==1:im=im.crop((im.width*.648,0,im.width,im.height*.405))
   if mode==2:im=im.crop((0,0,im.width*.69,im.height*.18))
   im.thumbnail((cw,ch-13));x=j%wide*cw;y=j//wide*ch;canvas.paste(im,(x,y));draw.text((x,y+ch-13),str(i))
 canvas.save(root/'hall_sheet.jpg',quality=95)
if __name__=='__main__':
 _,mode,w,c,*ids=sys.argv
 collage([int(x) for x in ids],int(w),int(c),int(mode))
