"""Find readable subtitles and changing action/HUD regions inside each sampling window.
These changes are sampling signals only, not evidence of a particular keypress."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'decoder'))
import numpy as np
from PIL import Image
class Timeline:
 def __init__(self,seconds,groups):
  self.step=seconds/(6*groups);self.limit=6*groups;self.times=[];self.pick=None;self.prev=None;self.next=0
 def consider(self,frame,t,folder):
  if t<self.next:return
  self.next=t+.35
  if t>=(len(self.times)+1)*self.step:self.flush(folder)
  if len(self.times)>=self.limit:return
  rel=t/self.step-len(self.times)
  score=1-abs(rel-.5)
  if frame.format.name in ('yuv420p','yuvj420p','nv12'):
   plane=frame.planes[0]
   y=np.frombuffer(plane,dtype=np.uint8,count=frame.height*plane.line_size).reshape(frame.height,plane.line_size)[:,:frame.width]
   small=y[::max(frame.height//120,1),::max(frame.width//220,1)].astype(np.int16)
   hh,ww=small.shape
   bands=np.vstack((small[:hh//6,ww//9:-ww//9],small[-hh//6:,ww//9:-ww//9]))
   edges=np.mean(np.abs(np.diff(bands,axis=1))>85)
   score+=min(.75,edges*10)
   if self.prev is not None and self.prev.shape==small.shape:
    diff=np.abs(self.prev-small)
    score+=min(.4,float(np.mean(diff[hh//5:4*hh//5])>15)*.2+np.mean(diff[3*hh//4:,3*ww//4:])/160)
   self.prev=small
  if self.pick is None or score>self.pick[0]:
   self.pick=(score,t,frame)
 def flush(self,folder):
  if self.pick is None:return
  _,t,frame=self.pick;self.pick=None
  i=len(self.times);k=i%6
  if k==0:self.page=Image.new('RGB',(960,810))
  self.page.paste(frame.reformat(width=480,height=270,format='rgb24').to_image(),(k%2*480,k//2*270))
  if k==5:self.page.save(folder/(str(i//6)+'.png'),compress_level=1)
  self.times.append(round(t,2))
