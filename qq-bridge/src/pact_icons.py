"""Local Hades I result-screen icon reader. Only NumPy is needed at runtime.

The two rows are fixed by the order in MetaUpgradeData.lua:882 and :924.
Coordinates below refer to a centered 1920x1080 viewport. The total heat
number and record table are never sampled. Labels require a result-title
anchor plus a quorum of independently matched slots, including their digits.
"""
import numpy as np

# x1,y1,x2,y2 over the symbol, and a small separate numeric readout.
# The model holds only 1-D projections of pooled color/brightness histograms.
# No image patches, text, player IDs, record times or filesystem paths.
P = {
    'extreme': (450,30,520,75, 459,49,482,73),
    'health':  (520,34,586,74, 533,49,566,73),
    'speed':   (773,29,846,75, 797,49,824,73),
    'lock':    (899,29,965,74, 930,49,965,73),
    'blue':    (968,30,1028,75, 997,49,1020,73),
    'reduce':  (1030,30,1097,75, 1068,49,1090,73),
    'timer':   (1098,29,1168,75, 1110,48,1135,72),
}
M = {
    'strike':  (183,90,270,134, 209,108,249,132),
    'recover': (277,90,339,134, 302,108,335,132),
    'lives':   (361,90,432,134, 394,108,423,132),
    'dash':    (446,90,516,134, 477,108,510,132),
    'stored':  (532,90,618,134, 557,108,600,132),
    'ammo':    (630,90,704,134, 656,108,693,132),
    'money':   (718,90,800,134, 736,108,787,132),
    'life':    (807,90,888,134, 829,108,879,132),
    'bonus':   (893,90,971,134, 920,108,962,132),
    'reroll':  (1162,90,1227,134, 1192,108,1219,132),
}
LABELS = {
    'extreme': {'1':'极端措施1','2':'极端措施2','3':'极端措施3','4':'极端措施4'},
    'health': {'1':'敌血+15%','2':'敌血+30%'},
    'speed': {'1':'敌速+20%','2':'敌速+40%'},
    'lock': {'0':'未封镜','1':'封镜3','2':'封镜6','3':'封镜9','4':'封镜12'},
    'blue': {'1':'蓝心1','2':'蓝心2'},
    'reduce': {'1':'减选1','2':'减选2'},
    'timer': {'1':'每区5分钟','2':'每区7分钟','3':'每区9分钟'},
    'strike': {'1':'背刺+50%','2':'满血首击+75%'},
    'recover': {'1':'过门回血3','2':'黑暗回血60%'},
    'lives': {'1':'百折不挠','2':'死里逃生3'},
    'dash': {'1':'额外冲刺','2':'无情抽身'},
    'stored': {'1':'嵌弹增伤50%','2':'嵌弹减速30%'},
    'ammo': {'1':'额外血石2','2':'冥河回弹3秒'},
    'money': {'1':'初始金币100','2':'利息15%'},
    'life': {'1':'生命+50','2':'生命高于80%时增伤25%'},
    'bonus': {'1':'每神增伤5%','2':'双负面增伤40%'},
    'reroll': {'1':'重投祝福4','2':'重投房间8','3':'重投祝福2'},
}
SLOTS={**P, **M}
VERSION=1

def _region(rgb, box):
    x1,y1,x2,y2=box
    h,w=rgb.shape[:2]
    scale=min(w/1920,h/1080)
    xs=(np.arange(x1,x2,dtype=np.float32)+.5-960)*scale+(w-1)*.5
    ys=(np.arange(y1,y2,dtype=np.float32)+.5-540)*scale+(h-1)*.5
    ix,iy=xs.astype(np.int32),ys.astype(np.int32)
    dx=(xs-ix).astype(np.float32)[None,:,None]
    dy=(ys-iy).astype(np.float32)[:,None,None]
    ix,iy=ix[None,:],iy[:,None]
    top=rgb[iy,ix]*(1-dx)+rgb[iy,ix+1]*dx
    bottom=rgb[iy+1,ix]*(1-dx)+rgb[iy+1,ix+1]*dx
    return top*(1-dy)+bottom*dy

def _profile(a):
    # Histograms of ink coverage by row and column, no spatial raster.
    def pool(x):
        n=len(x)//2
        return (x[:2*n:2]+x[1:2*n:2])*.5
    return np.concatenate([pool(a.mean(0)),pool(a.mean(1))])

def _signals(z):
    low=z.min(2)
    white=np.clip((low-98)/126,0,1)
    high=z.max(2)
    color=np.clip((high-low-38)/130,0,1)*np.clip((high-108)/84,0,1)
    return white,color

def _heading(rgb):
    # Separate evidence for the victory title and two rows of statistics.
    # Do not use the values to the right of the labels.
    boxes=((1502,110,1658,164),(1326,220,1470,305))
    return [_profile(_signals(_region(rgb,box))[0]) for box in boxes]

def _slot(z,box):
    x,y,r,b,l,t,u,v=box
    crop=z[y-29:b-29,x-183:r-183]
    white,color=_signals(crop)
    symbol=np.concatenate([_profile(white),_profile(color),
        (crop*color[:,:,None]).mean(axis=(0,1))*.02])
    digits=_profile(white[t-y:v-y,l-x:u-x])
    return symbol,digits

def _distance(a,b):
    # Relative distance penalizes missing strokes, including blank digits.
    a=np.asarray(a,dtype=np.float32);b=np.asarray(b,dtype=np.float32)
    return np.linalg.norm(a-b)/(max(float(np.linalg.norm(a)),float(np.linalg.norm(b)),.08))

def _predict(features,refs):
    symbol,digits=features
    choices=[]
    for cls,prototypes in refs.items():
        for p,q in prototypes:
            sim=_distance(symbol,p)
            dig=_distance(digits,q)
            choices.append((max(sim,dig),cls))
    if not choices:return None
    choices.sort()
    best,cls=choices[0]
    if best>.32:return None
    other=next((d for d,label in choices if label!=cls),1.)
    if other-best<.08 or best>.73*other:return None
    return cls

def recognize(rgb,model):
    """Return safe local labels only. Empty strings mean insufficient evidence."""
    empty={'pact':'','mirror':'','slots':{},'layout':False}
    if (not isinstance(rgb,np.ndarray) or rgb.ndim!=3 or rgb.shape[2]!=3 or
        rgb.dtype!=np.uint8 or not isinstance(model,dict) or model.get('schema')!=VERSION):
        return empty
    h,w=rgb.shape[:2]
    if w<1040 or h<585 or not 1.45<w/h<2.5:return empty
    try:
        head=_heading(rgb)
        if not any(len(ref)==2 and _distance(head[0],ref[0])<.50 and _distance(head[1],ref[1])<.56
                   for ref in model['headings']):return empty
        z=_region(rgb,(183,29,1227,134))
        slots={}
        for k,box in SLOTS.items():
            cls=_predict(_slot(z,box),model['slots'].get(k,{}))
            if k=='lock' and cls=='0':
                # Don't turn a blank mask, a cropped row or a black bar into
                # "mirror unlocked". The greyed-out clock must still be visible.
                dial=z[4:41,719:760].astype(np.float32)
                if np.std(dial.mean(2))<7:continue
            if cls in LABELS[k]:slots[k]=LABELS[k][cls]
    except (KeyError,ValueError,IndexError,TypeError):
        return empty
    if len(slots)<4:return empty
    lock={'封镜3':9,'封镜6':6,'封镜9':3,'封镜12':0}.get(slots.get('lock'),12)
    # A disabled mirror is evidence against an active label, not a source
    # of guessed mirror perks. Never fill unobserved slots.
    for idx,k in enumerate(M):
        if (0,1,2,3,4,5,6,7,8,11)[idx]>=lock:slots.pop(k,None)
    pact='、'.join(slots[k] for k in P if k in slots)
    mirror='、'.join(slots[k] for k in M if k in slots)
    if lock==0:mirror='封镜12，镜子天赋全部禁用'
    if not pact and not mirror:return empty
    return {'pact':pact,'mirror':mirror,'slots':slots,'layout':True}
