"""Local Hades II Arcana; identify pictures, not implied loadouts.
Input: an uncropped RGB ndarray. Runtime dependencies: numpy and stdlib only.
"""
import numpy as np

# The central art is stable across locked, unpinned and equipped graphics.
# Retain normalized luminance features only, excluding the four corner badges.
def _feature(patches):
    x=patches.astype(np.float32)
    if x.ndim==4:
        x=x[...,0]*.30+x[...,1]*.59+x[...,2]*.11
    x=x[:,1:-1,1:-1].reshape(len(x),-1)
    x-=x.mean(axis=1,keepdims=True)
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-6)

def _sample(gray,cx,cy,width,height):
    # Half-pixel offsets and lightly averaged subpixel sampling reduce aliasing.
    h,w=gray.shape
    x=cx[:,None]-.5+width*((np.arange(15)+.5)/15-.5)
    y=cy[:,None]-.5+height*((np.arange(23)+.5)/23-.5)
    x0=np.rint(x-width/60).astype(np.int32).clip(0,w-1)
    x1=np.rint(x+width/60).astype(np.int32).clip(0,w-1)
    y0=np.rint(y-height/92).astype(np.int32).clip(0,h-1)
    y1=np.rint(y+height/92).astype(np.int32).clip(0,h-1)
    return (gray[y0[:,:,None],x0[:,None,:]]+gray[y0[:,:,None],x1[:,None,:]]+
            gray[y1[:,:,None],x0[:,None,:]]+gray[y1[:,:,None],x1[:,None,:]])*.25

def _layout(w,h,layout):
    scale=min(w/1920,h/1080)
    pos=np.arange(25)
    if layout.startswith('tray'):
        # TraitTrayData.lua:135-153. Card art is 810x1260 times .5 times .21.
        dx=88 if layout=='tray21' else 100
        cx=(70+pos//5*dx)*scale
        cy=h+(-870+pos%5*135)*scale
        return cx,cy,85.05*scale,132.3*scale
    z=int(layout[-1])
    factor=5/z
    ystart=170-25*(1-(z-3)/2)
    cx=(w-1920*scale)/2+(112+pos%5*120)*scale*factor
    cy=(h-1080*scale)/2+(ystart+pos//5*175)*scale*factor
    return cx,cy,112.3875*scale*factor,174.825*scale*factor

def _states(rgb,cx,cy,cw,ch):
    # At the altar, a light card border alone is ambiguous on upgrade screens.
    # Demand the equipped green cost glyph as well (Color.LightGreen).
    def region(x,y,dx,dy):
        return rgb[max(0,round(cy+(y-dy)*ch)):round(cy+(y+dy)*ch),
                   max(0,round(cx+(x-dx)*cw)):round(cx+(x+dx)*cw),:3].astype(np.float32)
    sides=[region(x,0,.025,.22) for x in (-.433,.433)]
    if any(not side.size for side in sides):return False
    if not all(np.mean((s[...,0]>120)&(s[...,1]>100)&(s[...,2]>75))>.45 for s in sides):return False
    glyph=region(.303,-.395,.069,.067)
    if not glyph.size:return False
    red,green,blue=glyph.transpose(2,0,1)
    lit=(green>160)&(green-red>38)&(green-blue>35)&(abs(red-blue)<46)&(red>66)
    return lit.sum()>=max(3,.055*lit.size)

def _empty():
    return dict(game=2,cards=[],active=[],layout=False,page='unknown',mode='')

def recognize(rgb,model):
    """Only use decoded, local game screenshots. Abstain on low visual agreement."""
    if not isinstance(model,dict) or model.get('schema')!='arcana-1':return _empty()
    if not isinstance(rgb,np.ndarray) or rgb.ndim!=3 or rgb.shape[2]<3:return _empty()
    h,w=rgb.shape[:2]
    if min(w,h)<90:return _empty()
    single=.59<=w/h<=.695
    if not single and (not 1.45<=w/h<=2.45 or w<750):return _empty()
    try:
        cards=model['cards']
        feat=np.asarray([c[k] for c in cards for k in ('descriptor','dim')],np.float32)
        names=[c['name'] for c in cards]
        if feat.shape!=(50,273) or len(set(names))!=25 or not np.isfinite(feat).all():return _empty()
        feat=feat/np.maximum(1e-6,np.linalg.norm(feat,axis=1,keepdims=True))
    except (ValueError,KeyError,TypeError):return _empty()
    # All card slots occupy the left side. Do not read right-side chat overlays.
    end=w if single else int(w*.59)
    crop=rgb[:,:end,:3]
    gray=crop[...,0]*np.float32(.30)+crop[...,1]*np.float32(.59)+crop[...,2]*np.float32(.11)
    def match(cx,cy,cw,ch):
        x=_feature(_sample(gray,cx,cy,cw,ch))
        return np.einsum('ij,kj->ik',x,feat,optimize=False).reshape(-1,25,2).max(axis=2)
    if single:
        sim=match(np.array([w/2]),np.array([h/2]),w,h)[0]
        a,b=np.argsort(sim)[-2:]
        if sim[b]>=.66 and sim[b]-sim[a]>=.16:
            return dict(game=2,cards=[names[b]],active=[],layout=False,page='single',mode='')
        return _empty()
    scale=min(w/1920,h/1080)
    best=[];best_strength=0
    # Screen-center anchored altar and bottom-left anchored equipped tray.
    for layout in ['altar5','altar4','altar3','tray','tray21']:
        altar=layout.startswith('altar')
        z=int(layout[-1]) if altar else 5
        indices=np.array([k for k in range(25) if k//5<z and k%5<z])
        ax,ay,cw,ch=_layout(w,h,layout)
        positions=[(x,y) for y in (0,-4,4,26,31,36) for x in (0,-3,3)]
        cx=np.array([ax[indices]+x*scale for x,y in positions]).reshape(-1)
        cy=np.array([ay[indices]+y*scale for x,y in positions]).reshape(-1)
        similarities=match(cx,cy,cw,ch).reshape(len(positions),len(indices),-1)
        top=similarities.argmax(axis=2)
        scores=similarities.max(axis=2)
        good=(scores>=.57)&(scores-np.partition(similarities,-2,axis=-1)[:,:,-2]>=.12)
        if altar:good&=top==indices[None,:]
        strength=(good*scores).sum(axis=1)
        row=int(np.argmax(strength))
        if good[row].sum()<3 or strength[row]<=best_strength:continue
        slots=indices[good[row]]
        labels=top[row,good[row]]
        if not altar:
            # The equipped tray traverses the default card order and fills
            # five rows per column. Reject inconsistent or misaligned crops.
            if slots[0]>1 or np.any(np.diff(labels)<np.diff(slots)):continue
            if layout=='tray21' and slots[-1]<20:continue
            if layout=='tray' and slots[-1]>=20:continue
        dx,dy=positions[row]
        best_strength=strength[row]
        best=[(layout,int(k),int(i),float(s),ax[k]+scale*dx,ay[k]+scale*dy,cw,ch)
              for k,i,s in zip(slots,labels,scores[row,good[row]])]
    if not best:return _empty()
    page=best[0][0]
    active=[]
    # TraitTrayShowMetaUpgrades in TraitTrayLogic.lua:529-638 only adds cards
    # with Equipped and HeroHasTrait. Do not extend this to arbitrary grids.
    for kind,k,i,s,x,y,cw,ch in best:
        if s<(.65 if kind.startswith('tray') else .60):continue
        if kind.startswith('tray') or _states(rgb,x,y,cw,ch):
            active.append(names[i])
    grasp=sum(c['cost'] for c in cards if c['name'] in active)
    return dict(game=2,identifiedGrasp=grasp,cards=[names[i] for _,_,i,*_ in best],active=active,
                layout=True,page=page,mode="tray" if page.startswith("tray") else "altar",slots=[k+1 for _,k,*_ in best],
                minScore=round(min(r[3] for r in best),4))
