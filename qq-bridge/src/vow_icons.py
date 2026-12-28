"""Hades II: read visible costs, never infer card names or hidden vows.
Runtime: NumPy only. See RunClearLogic.lua:84, TraitTrayData.lua:49-54,136,
HelpText.zh-CN.sjson:9948 and MetaUpgradeCardScreenLogic.lua:763-770.
"""
import numpy as np

VOW_NAMES=('躁乱之誓','猖獗之誓','缠怨之誓','尖牙之誓','傲慢之誓')

def _view(a):
    h,w=a.shape[:2]
    scale=min(w/1920,h/1080)
    W,H=round(w/scale),round(h/scale)
    def patch(x,y,dx,dy):
        X=(np.arange(x,x+dx,dtype=np.float32)+.5)*scale-.5
        Y=(np.arange(y,y+dy,dtype=np.float32)+.5)*scale-.5
        ix=X.astype(int)[None,:];iy=Y.astype(int)[:,None]
        fx=(X-ix).astype('f')[:,:,None]
        fy=(Y[:,None]-iy).astype('f')[:,:,None]
        return ((1-fy)*(a[iy,ix]*(1-fx)+a[iy,ix+1]*fx)+
                 fy*(a[iy+1,ix]*(1-fx)+a[iy+1,ix+1]*fx))
    return W,H,patch

def _profile(a):
    # Coarse row/column histograms only; no frame pixels in the model.
    def pool(v):
        n=len(v)//2
        return (v[:2*n:2]+v[1:2*n:2])*.5
    return np.concatenate((pool(a.mean(0)),pool(a.mean(1))))

def _white(p):
    return np.clip((p.min(2)-125)/92,0,1)
def _gap(v,w):
    if len(v)!=len(w):return 10
    return float(np.linalg.norm(v-w)/max(np.linalg.norm(v),np.linalg.norm(w),.01))

def _title(frame,dy=0):
    W,H,get=frame
    return _profile(_white(get(W//2-83,(H-1080)//2+13+dy,166,76)))

def _chip(im,kind):
    r,g,b=im.transpose((2,0,1))
    y,x=np.indices(r.shape)
    if kind=='arcana':mask=(g>120)&(b>95)&(g-r>40)&(b-r>35)
    elif kind=='fear':mask=(b>140)&(b-r>45)&(b-g>55)
    else:mask=(r>174)&(r-b>72)&(g-b>26)
    mask &= (x-18)**2+(y-18)**2<=16**2
    return _profile(mask.astype('f'))

def _digits(im):
    mask=_white(im)
    # Normalize to visible glyph bounds. Preserve digit widths and gaps.
    yr,xr=np.where(mask>.40)
    if len(yr)<25:return None
    glyph=mask[yr.min():yr.max()+1,xr.min():xr.max()+1]
    h,w=glyph.shape
    if not (14<=h<=24 and 3<=w<=34):return None
    v=glyph[(np.arange(20)*h//20)[:,None],np.arange(32)*w//32]
    return np.concatenate([_profile(v),_profile(v[:,:16]),_profile(v[:,16:]),
                            _profile(v[:10]),_profile(v[10:]),[w/7,h/8]])

def _icon(frame,x,y,kind):
    return _chip(frame[2](x-18,y-18,36,36),kind)
def _value(frame,x,y):
    return _digits(frame[2](x+18,y-12,37,28))

def _match(v,refs):
    if v is None:return None
    ranks=sorted((min(_gap(v,np.array(q)) for q in values),int(k)) for k,values in refs.items())
    if len(ranks)<2 or ranks[0][0]>.20 or ranks[1][0]-ranks[0][0]<.055:return None
    return ranks[0][1]

def _vows(frame):
    # Verify the actual Chinese name and Roman level separately for each
    # row. A purple skull counter alone never suffices to identify a vow.
    W,H,get=frame
    out=[]
    for j in range(5):
        y=H-902+round(j*123.5)
        def read(x,width):
            r,g,b=get(x,y-20,width,43).transpose(2,0,1)
            return _profile(((b>125)&(b-r>72)&(b-g>19)).astype('f'))
        out.append([read(548,148),read(1276,111)])
    return out

def recognize(rgb,model):
    """Read the result header. A null fear also covers an absent purple tab."""
    result={'game':2,'pact':'','arcana':'','fear':None,'layout':False}
    if (not isinstance(rgb,np.ndarray) or rgb.ndim!=3 or rgb.shape[2]!=3 or
        rgb.dtype!=np.uint8 or not isinstance(model,dict) or model.get('schema')!=2):return result
    h,w=rgb.shape[:2]
    if min(w,h)<600 or not 1.52<=w/h<=2.35:return result
    try:
        frame=_view(rgb)
        W,H,get=frame
        # Left-side tabs are measured from the bottom; center headings
        # use the centered 16:9 viewport. Window borders are optional.
        hit=None
        for off in (0,30):
            for dy in (0,-2,2,-5,5):
                y=H-974+off+dy
                for x in (222,277,218,214):
                    if x==277 and off:continue
                    d1=_gap(_icon(frame,x,y,'arcana'),np.array(model['hand']))
                    if d1>.42:continue
                    d2=_gap(_icon(frame,x-110,y,'gold'),np.array(model['gold']))
                    if d2>.44:continue
                    cost=d1+d2
                    if not hit or cost<hit[0]:hit=(cost,x,y,off)
        if not hit:return result
        _,x,y,off=hit
        # Require a victory header, not merely the in-run trait tray.
        if not any(_gap(_title(frame,off+j),np.array(ref))<.39
                   for j in (0,-3,3) for ref in model['title']):return result
        result['layout']=True
        points=_match(_value(frame,x,y),model['cost'])
        if points is not None and 1<=points<=100:result['arcana']='已用悟性'+str(points)
        if x<=222 and _gap(_icon(frame,x+110,y,'fear'),np.array(model['skull']))<.42:
            n=_match(_value(frame,x+110,y),model['difficulty'])
            if n is not None and 1<=n<=100:result['fear']=n
            # Only the demonstrated five-row, level-II layout is supported.
            # Reject other panels and any changed/occluded row.
            rows=_vows(frame)
            if len(model['vows'])==5 and all(
                    len(ref)==2 and all(_gap(v,np.asarray(t))<.12 for v,t in zip(pair,ref))
                    for pair,ref in zip(rows,model['vows'])):
                result['pact']='、'.join(name+'2' for name in VOW_NAMES)
        return result
    except (IndexError,ValueError,TypeError,KeyError):
        return {'game':2,'pact':'','arcana':'','fear':None,'layout':False}
