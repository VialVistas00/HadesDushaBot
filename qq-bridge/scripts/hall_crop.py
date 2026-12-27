from hall_util import *
start=int(sys.argv[1]);n=int(sys.argv[2]); cols=5;cw=247;ch=140
out=Image.new('RGB',(cols*cw,((n+cols-1)//cols)*ch))
draw=ImageDraw.Draw(out)
for j,i in enumerate(range(start,min(len(pics),start+n))):
 with Image.open(pics[i]) as im:
  w,h=im.size
  aw=min(w,h*16/9);ah=min(h,w*9/16)
  x=(w-aw)/2;y=(h-ah)/2
  im=im.crop((x+.672*aw,y+.03*ah,x+.98*aw,y+.379*ah)).resize((205,139),Image.Resampling.LANCZOS)
  out.paste(im,(j%cols*cw+39,j//cols*ch))
  draw.text((j%cols*cw+6,j//cols*ch+60),str(i),fill='yellow')
out.save(root/'hall_sheet.jpg',quality=96)
