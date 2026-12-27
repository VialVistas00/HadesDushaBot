from hall_util import *
start=int(sys.argv[1]);n=int(sys.argv[2]);cols=8;cw=157;ch=238
out=Image.new('RGB',(cols*cw,((n+cols-1)//cols)*ch))
draw=ImageDraw.Draw(out)
for j,i in enumerate(range(start,min(len(pics),start+n))):
 with Image.open(pics[i]) as im:
  w,h=im.size
  aw=min(w,h*16/9);ah=min(h,w*9/16)
  x=(w-aw)/2;y=(h-ah)/2
  im=im.crop((x+.257*aw,y+.131*ah,x+.46*aw,y+.886*ah)).resize((155,222),Image.Resampling.LANCZOS)
  out.paste(im,(j%cols*cw,j//cols*ch+15))
  draw.text((j%cols*cw+6,j//cols*ch),str(i),fill='yellow')
out.save(root/'hall_sheet.jpg',quality=96)
