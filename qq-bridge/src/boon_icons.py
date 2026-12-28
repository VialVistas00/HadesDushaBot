"""CPU-only, no-I/O inference for the Hades result-screen trait tray.

Input is uint8 RGB, not OpenCV BGR. Labels come only from locally compiled
GUI signatures, never from OCR row order. Unknown or shared icons abstain.
"""
import numpy as np
from functools import lru_cache

@lru_cache(maxsize=2)
def _basis(game,partial=False):
    x,y=np.meshgrid(np.arange(-8,9),np.arange(-8,9))
    mask=(np.abs(x)+np.abs(y)<=8) if game==1 else (x*x+y*y<=72)
    if partial:mask&=(y<1)&((x>0)|(y>-5))
    points=np.stack([x[mask],y[mask]],axis=1).astype(np.float32)/18
    # Fixed, non-invertible projection; shipped data is a quantized feature
    # vector, without sprite pixels, reference crops or chat metadata.
    proj=np.random.Generator(np.random.PCG64(25139+game)).standard_normal((len(points)*3+3,180)).astype(np.float32)
    return points,proj

def _features(rgb,points,sizes,game=1,partial=False,get_pixels=False):
    h,w=rgb.shape[:2]
    grid,projection=_basis(game,partial)
    size=np.asarray(sizes,dtype=np.float32).reshape(-1,1,1)
    sample=np.asarray(points,dtype=np.float32)[:,None,:]+grid*size-.5
    # Nine taps cover a small cell. Avoid dependency on an image library.
    radius=np.maximum(0.7,size/40)
    raw=np.zeros((*sample.shape[:2],3),np.float32)
    for x in (-1,0,1):
        for y in (-1,0,1):
            pix=np.rint(sample+radius*np.array([x,y],np.float32)).astype(np.int32)
            raw+=rgb[np.clip(pix[:,:,1],0,h-1),np.clip(pix[:,:,0],0,w-1)]
    raw/=9
    return raw if get_pixels else _embed(raw,projection,partial)

def _embed(raw,projection,partial=False):
    mu=raw.mean(axis=1,keepdims=True)
    z=(raw-mu)/(raw.std(axis=1,keepdims=True)+22)
    color=(mu[:,0,:]-110)/(45 if partial else 12)
    src=np.concatenate([z.reshape(len(z),-1),color],axis=1)
    feature=src@projection
    return feature/np.maximum(np.linalg.norm(feature,axis=1,keepdims=True),1.e-5)

def _positions(game):
    if game==1:
        # TraitTrayScripts.lua:88-107; UIData.lua:2484,2636-2639.
        return [(50,300+93.5*i) for i in range(5)] + [
            (122+64*i,300+93.5*(y+.5*(i%2==0))) for i in range(6) for y in range(5+i%2)]
    return [(50,240+90*j) for j in range(2,7)]+[(50+95*i,240+90*j) for i in range(1,5) for j in range(7)]

def _matrix(rgb,game,model,offset=(0,0),partial=False):
    h,w=rgb.shape[:2]
    scale=min(w/1920,h/1080)
    xy=(np.array(_positions(game),np.float32)+offset)*scale+((w-1920*scale)/2,(h-1080*scale)/2)
    shifts=np.array([(x,y) for x in (-1.25,0,1.25) for y in (-1.25,0,1.25)],np.float32)
    pts=xy[:,None,:]+shifts*scale
    f=_features(rgb,pts.reshape(-1,2),scale*65,game,partial=partial and game==2)
    targets=np.asarray(model['pinned' if partial else 'vectors'],dtype=np.float32)
    targets/=np.maximum(np.linalg.norm(targets,axis=1,keepdims=True),1.e-5)
    scores=(f@targets.T).reshape(len(xy),len(shifts),len(targets)).max(1)
    return scores

@lru_cache(maxsize=3)
def _header_grid(game):
    # A small projected word-shape signature from the result banner
    # rejects unrelated game views with a similar tray layout.
    cx,cy,bw,bh=(1580,140,130,50) if game==1 else (965,51,160,72)
    xx,yy=np.meshgrid(np.linspace(-bw/2,bw/2,42),np.linspace(-bh/2,bh/2,17))
    g=np.stack([xx.ravel()+cx,yy.ravel()+cy],axis=1).astype('f')
    basis=np.random.Generator(np.random.PCG64(34711+game)).standard_normal((len(g),132)).astype('f')
    return g,basis

def _header(rgb,game,offsets):
    h,w=rgb.shape[:2]
    grid,basis=_header_grid(game)
    scale=min(w/1920,h/1080)
    center=np.array([(w-1920*scale)/2,(h-1080*scale)/2],np.float32)
    xy=(grid[None,:,:]+np.array(offsets,np.float32)[:,None,:])*scale+center-.5
    gray=np.zeros(xy.shape[:2],np.float32)
    for a in (-.85,.85):
        for b in (-.85,.85):
            pix=np.rint(xy+scale*np.array([a,b],np.float32)).astype(np.int32)
            gray+=rgb[np.clip(pix[:,:,1],0,h-1),np.clip(pix[:,:,0],0,w-1)].mean(axis=2)
    scores=(gray-gray.mean(axis=1,keepdims=True))@basis
    return scores/np.maximum(np.linalg.norm(scores,axis=1,keepdims=True),1.e-5)

def _align(rgb,game,model):
    v=np.array(model['headers'],np.float32)
    v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-5)
    # The sequel anchors the result banner to centre, but its tray to
    # bottom left; allow the extra desktop window caption when present.
    ys=range(-4,5,2) if game==1 else [*range(-8,9,2),*range(24,39,2)]
    offsets=[(x,y) for y in ys for x in range(-4,5,2)]
    score=(_header(rgb,game,offsets)@v.T).max(axis=1)
    idx=int(np.argmax(score))
    return float(score[idx]),offsets[idx]

def _choose(scores,model,pinned=False,game=1):
    rows=[]
    for i,scores1 in enumerate(scores):
        a,b=np.argpartition(-scores1,1)[:2]
        val=float(scores1[a])
        threshold,gap=((.89,.08) if game==2 else (.88,.025)) if pinned else (.892,.09)
        if val<threshold or val-float(scores1[b])<gap or int(a) in model['blocked']:
            continue
        if model['slots'][a]!=(i if i<5 else -1):
            continue
        rows.append((i,model['labels'][a],round(val,3)))
    return rows

def recognize(rgb,model):
    """Return unique, stable tray labels; reject uncertain screens and slots."""
    empty={'boons':[],'game':0,'matches':[]}
    if not isinstance(rgb,np.ndarray) or rgb.ndim!=3 or rgb.shape[2]!=3 or rgb.dtype!=np.uint8:
        return empty
    h,w=rgb.shape[:2]
    if w<960 or h<535 or not 1.48<=w/h<=2.4 or not isinstance(model,dict) or model.get('version')!=1:
        return empty
    for game in (1,2):
        data=model.get(str(game))
        if not data:continue
        score,offset=_align(rgb,game,data)
        if score<.67:continue
        candidates=[]
        offsets=[(0,0),offset]
        if game==2:
            # TraitTrayData.lua:34; TraitTrayLogic.lua:369 and HUDData.lua:92
            scale=min(w/1920,h/1080)
            origin=(-round((w/scale-1920)/2,1),round((h/scale-1080)/2,1))
            offsets=[origin,(origin[0]+offset[0],origin[1]+offset[1])]
            if offset[1]>=24:offsets.append((origin[0],origin[1]+31/scale))
        for delta in dict.fromkeys(offsets):
            plain=_choose(_matrix(rgb,game,data,delta),data)
            if 'pinned' in data:
                pin=_choose(_matrix(rgb,game,data,delta,True),data,True,game)
                used={i for i,name,s in plain}
                plain.extend(t for t in pin if t[0] not in used)
            candidates.append(plain)
        hits=max(candidates,key=lambda a:sum(t[2] for t in a))
        if len(hits)<2 or max(s for _,_,s in hits)<.90:continue
        seen=set()
        matches=[]
        for i,name,s in sorted(hits,key=lambda z:-z[2]):
            if name in seen:continue
            seen.add(name)
            matches.append({'slot':i,'name':name,'score':s})
        if len(matches)<2:continue
        matches.sort(key=lambda x:x['slot'])
        return {'game':game,'boons':[x['name'] for x in matches],'matches':matches}
    return empty
