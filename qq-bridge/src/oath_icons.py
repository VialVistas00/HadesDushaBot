"""Read Hades II active vow names and visible ranks. No total-fear lookup.

Tray: independent agreement between the equipped tiles and each pinned row,
including rank text, rank color and item maximum. Shrine: fixed layout plus
active pips. mode='shrine' is a settings screen, never evidence of a win.
Runtime dependencies: NumPy and Python standard library only.
"""
import numpy as np

def _icon(a):
    """Opponent-color projections, not a stored icon raster."""
    x=a.astype(np.float32)
    hue=np.maximum(0,x-x.min(axis=2,keepdims=True)-16)
    # A few antialiased pixels can shift around a compressed icon. Pool along
    # both axes and in quadrants so the model stores no per-pixel arrays.
    mats=[]
    for part in (hue,hue[:18],hue[18:]):
        hist=part.reshape(len(part),12,3,3).mean((0,2))
        mats.append(hist.ravel())
    mats.append(hue.reshape(12,3,36,3).mean((1,2)).ravel())
    vec=np.concatenate(mats)
    return vec/max(1,np.linalg.norm(vec))

def _sampler(rgb):
    h,w=rgb.shape[:2]
    scale=min(w/1920,h/1080)
    W,H=round(w/scale),round(h/scale)
    def get(x,y,width,height=None,n=None):
        height=height or width
        nx=n or width;ny=n or height
        xx=(x+(np.arange(nx,dtype='f')+.5)*width/nx)*scale-.5
        yy=(y+(np.arange(ny,dtype='f')+.5)*height/ny)*scale-.5
        ix=xx.astype(int)[None,:];iy=yy.astype(int)[:,None]
        dx=(xx-ix).astype('f')[:,:,None]
        dy=(yy[:,None]-iy).astype('f')[:,:,None]
        return (1-dy)*(rgb[iy,ix]*(1-dx)+rgb[iy,ix+1]*dx)+dy*(rgb[iy+1,ix]*(1-dx)+rgb[iy+1,ix+1]*dx)
    return W,H,get

def _match(get,matrix,x,y,size):
    a=get(x-size/2,y-size/2,size,n=36)
    colors=a.max(2)-a.min(2)
    if np.count_nonzero(colors>52)<85:return None
    scores=matrix@_icon(a)
    order=np.argsort(scores)
    best=int(order[-1])
    if scores[best]<.892 or scores[best]-scores[order[-2]]<.034:return None
    return best

def _open(get,h):
    # TraitTrayData.lua:49–54. Rightmost active tab shows the skull on a
    # turquoise background. A purple counter on a closed tab is insufficient.
    for x in (332,277,387):
        a=get(x-18,h-992,36)
        r,g,b=a.transpose(2,0,1)
        if ((b>128)&(b-g>48)&(b-r>46)).sum()<95:continue
        r,g,b=get(x+3,h-997,59,44).transpose(2,0,1)
        if ((g>87)&(b>87)&(g-r>37)&(b-r>37)).sum()>240:return True
    return False

def _active_grid(get,h,matrix):
    # TraitTrayLogic.lua:644–736. Hidden or disabled icons cannot authorize
    # rank assignment. The tray orders active vows by ShrineUpgradeOrder.
    ids=set()
    for i in range(17):
        x=65+(i%4)*120;y=h-600+(i//4)*80
        idx=_match(get,matrix,x,y,60)
        if idx is not None:ids.add(idx)
    return ids


def _rank(get,y,palette):
    # TraitTrayLogic.lua:1634-1640 supplies the SAME rarity color to
    # both title and rank. Verify both and the visible Roman numeral.
    def pixels(p):
        peak=p.max(2,keepdims=True)
        color=p/np.maximum(peak,1)
        return np.stack([(np.abs(color-c).max(2)<.29)&(peak[:,:,0]>110) for c in palette])
    rank=pixels(get(1240,y-15,146,40))
    title=pixels(get(546,y-19,168,39))
    rs=rank.sum((1,2));ts=title.sum((1,2))
    k=int(rs.argmax())
    if k!=int(ts.argmax()) or rs[k]<310 or ts[k]<355:return None
    present=np.flatnonzero(rank[k].sum(0)>=3)
    gaps=np.where(np.diff(present)>=8)[0]
    if not len(gaps):return None
    # Rank occupies the isolated rightmost strokes. A wide gap between
    # the two I characters must not hide one of them.
    valid=[int(present[j+1]) for j in gaps if 103<=present[j+1]<=137 and present[j]-present[0]>=43]
    if not valid:return None
    start=min(valid)
    roman=rank[k][:,start:]
    cols=roman.sum(0)
    if not len(present) or not 134<=present[-1]<=142:return None
    vertical=np.flatnonzero(cols>=15)
    if not len(vertical):return None
    bars=np.split(vertical,np.flatnonzero(np.diff(vertical)>1)+1)
    if any(not 2<=len(b)<=8 for b in bars):return None
    if k<3:
        if len(bars)!=k+1 or not 2+8*k<=present[-1]-start+1<=9+13*k:return None
    else:
        # IV: one vertical followed by a V whose two arms converge.
        if len(bars)!=1 or not 17<=present[-1]-start+1<=38:return None
        rest=roman[:,bars[0][-1]+2:]
        upper=np.flatnonzero(rest[7:14].sum(0)>1)
        lower=np.flatnonzero(rest[23:31].sum(0)>1)
        if min(len(upper),len(lower))<2 or np.ptp(upper)<np.ptp(lower)+2:return None
    return k+1

def _tray(model,get,h,matrix):
    active=_active_grid(get,h,matrix)
    if not active:return {}
    palette=np.array(model['palette'],dtype='f')/255
    # TraitTrayData.lua:18-26 and TraitTrayLogic.lua:1019-1027.
    # Enumerate possible pin centers, NOT any predetermined combination.
    ys={0.,230.,460.}
    for count in range(4,9):
        ys.update(round(j*494/(count-1),2) for j in range(1,count))
    found={};conflicts=set()
    for dy in sorted(ys):
        y=h-900+dy
        idx=_match(get,matrix,523,y,42)
        if idx is None or idx not in active:continue
        rank=_rank(get,y,palette)
        if not rank or rank>len(model['costs'][idx]):continue
        if idx in found and found[idx]!=rank:conflicts.add(idx)
        found[idx]=rank
    return {k:r for k,r in found.items() if k not in conflicts}

def _pips(get,x,y,maximum):
    # ShrineData.lua:402-416. A full rank is purple; unfilled pips
    # are visibly grey. Missing or non-contiguous pips are not zeros.
    lit=[]
    for j in range(maximum):
        tile=get(x+26*j-12,y-9,22,16)
        r,g,b=tile.transpose(2,0,1)
        on=((b>130)&(b-g>65)&(r>26)).sum()
        grey=((tile.max(2)-tile.min(2)<36)&(tile.mean(2)>34)&(tile.max(2)<126)).sum()
        if on>=55:lit.append(1)
        elif on<=8 and grey>=45:lit.append(0)
        else:return None
    n=sum(lit)
    return n if n and lit==[1]*n+[0]*(maximum-n) else None

def _shrine(model,get,w,h,matrix):
    # Separate 4x4 settings page, plus the wide Rivals row. This is NOT a
    # victory page. Require multiple independent fixed-position matches.
    found={};icons=0
    for i,cost in enumerate(model['costs']):
        x=(w-1920)*.5+805+(i%4)*188
        y=(h-1080)*.5+95+(i//4)*116
        if i==16:x+=283+35
        if _match(get,matrix,x-68,y-5,60)!=i:continue
        icons+=1
        rank=_pips(get,x-22,y+14,len(cost))
        if rank:found[i]=rank
    return found if icons>=4 and len(found)>=2 else {}

def recognize(rgb,model):
    """slots maps recognized vow names to 1-based ranks. No total inferred."""
    empty={'game':2,'layout':False,'mode':'','pact':'','slots':{}}
    if not isinstance(model,dict) or model.get('schema')!=3:return empty
    if not isinstance(rgb,np.ndarray) or rgb.dtype!=np.uint8 or rgb.ndim!=3 or rgb.shape[2]!=3:return empty
    h,w=rgb.shape[:2]
    if w<1040 or h<585 or not 1.48<w/h<2.5:return empty
    try:
        matrix=np.asarray(model['projections'],dtype='f')
        if matrix.shape!=(17,144) or len(model['names'])!=17 or len(model['costs'])!=17:return empty
        matrix=matrix/np.maximum(1,np.linalg.norm(matrix,axis=1,keepdims=True))
        W,H,get=_sampler(rgb)
        if _open(get,H):
            mode='tray'
            found=_tray(model,get,H,matrix)
        else:
            mode='shrine'
            found=_shrine(model,get,W,H,matrix)
        if not found:return empty
        slots={model['names'][i]:found[i] for i in sorted(found)}
        if any(len(n)!=4 or not n.endswith('之誓') or not all('一'<=ch<='龥' for ch in n) for n in slots):return empty
        return {'game':2,'layout':True,'mode':mode,'slots':slots,
                'pact':'、'.join(name+str(level) for name,level in slots.items())}
    except (IndexError,KeyError,TypeError,ValueError):return empty
