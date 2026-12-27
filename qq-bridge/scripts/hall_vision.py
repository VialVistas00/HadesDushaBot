from hall_util import *
from vision_analyze import Vision
o=root/'hall_vl.json'
sys.stdout.reconfigure(encoding='utf8')
data=json.loads(o.read_text('utf8')) if o.exists() else {}
model=Vision()
try:
 start=time.time()
 for i,p in enumerate(pics):
  if str(i) in data:continue
  with Image.open(p) as im:
   im=im.convert('RGB'); w,h=im.size
   # Crop out decorative rows and timestamps at the bottom.
   img=im.crop((0,0,w,int(h*.73)))
   ans=model.infer(img,'这是哈迪斯截图。右侧有胜利/VICTORY结算表时，逐字识别本局数据（不要最佳值）。只需一行：胜利|已使用热度|本次清场时间分:秒.百分秒|中央显示的武器形态全称|中央可见的3个祝福或锤子名称（不含等级）。没有胜利表仅输出无。未显示项填-。',1248,75)
   data[str(i)]=ans[:160]
   tmp=o.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False),'utf8')
   for _ in range(50):
    try:tmp.replace(o);break
    except PermissionError:time.sleep(.15)
  if i%10==0:print(i,int(time.time()-start),ans[:72],flush=True)
finally:model.close()
