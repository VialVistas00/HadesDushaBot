from boon_assets import *
sys.path.insert(0,str(ROOT/'src'))
import boon_icons as bi
def build1(game=1):
 labels=mapping() if game==1 else mapping2()
 icons=dict(atlas(CONTENT/'Win/Packages' if game==1 else CONTENT2/'Packages/1080p',labels))
 groups=[];features=[];slots=[];blocked=[]
 for k,img in sorted(icons.items()):
  labels2=labels[k]
  t,name,slot=labels2[0]
  pos={'Melee':0,'Secondary':1,'Ranged':2,'Rush':3,'Shout':4,'Mana':4,None:-1}.get(slot,-2)
  if pos==-2 or not re.fullmatch('[一-龥]{2,9}',name):continue
  # Slot IDs can disambiguate an Athena dash from a non-slot Hermes boon.
  # Cast names differ on shield-4 etc., even with identical sprite.
  ok=(game==2 or pos!=2) and len({n for _,n,s in labels2 if s==slot})==1
  if not ok:blocked.append(len(groups))
  vec=bi._features(np.array(img),[(img.width/2,img.height/2)],130,game)[0]
  features.append(np.rint(vec*300).clip(-127,127).astype(np.int8).tolist())
  groups.append(name);slots.append(pos)
 return dict(labels=groups,vectors=features,slots=slots,blocked=blocked)
