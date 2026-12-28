"""First-slot matching only. Caller must first verify a Hades II victory page.
Input is an uncropped RGB ndarray. A low match or cropped/odd frame abstains.
The model contains compact centered icon descriptors, no user screenshots.
"""
import numpy as np

def _patches(rgb):
    h,w=rgb.shape[:2]
    if not 1.43<=w/h<=2.42 or w<960:return
    # Standard UI width of 1920. 16:10 letterboxed, ultra-wide frames use height.
    ratio=min(w/1920,h/1080)
    centre=np.array([50*ratio, h-840*ratio])
    for sz in (67,73,79,85):
        for dx in (-10,-7,-4,-1,2,5,8):
            x=centre[0]+ratio*dx
            y=centre[1]+np.arange(-12,39,3)*ratio
            shift=(np.arange(16)-7.5)*ratio*sz/16
            xx=np.rint(x+shift).astype(int).clip(1,w-2)
            yy=np.rint(y[:,None]+shift).astype(int)
            yield sum(rgb[yy[:,:,None]+by,xx[None,None,:]+bx,:3].astype('float32') for by in (-1,1) for bx in (-1,1)) / 4

def feature(batch):
    x=batch.astype(np.float32)
    # Ignore borders, text and pin; center each channel independently.
    yy,xx=np.mgrid[:16,:16].astype('float32')-7.5
    rr=xx*xx+yy*yy
    mask=rr<=44
    x=x[:,mask,:]
    basis=np.stack((np.ones_like(rr),xx,yy,rr,xx*yy,xx*xx-yy*yy),axis=2)[mask,:]
    q,_=np.linalg.qr(basis)
    x=x-q@(q.T@x)
    x=x.reshape(len(batch),-1)
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-6)

def _scores(rgb,model):
    patches=list(_patches(rgb))
    if not patches:return []
    A=feature(np.concatenate(patches))
    B=np.asarray([m['data'] for m in model['icons']],dtype=np.float32)
    B=B/np.maximum(np.linalg.norm(B,axis=1,keepdims=True),1e-6)
    scores=(A@B.T).max(axis=0)
    return sorted([(round(float(v),4),e['weapon'],e['aspect']) for v,e in zip(scores,model['icons'])],reverse=True)

def recognize(rgb,model):
    if not isinstance(model,dict) or model.get('schema')!=1:return None
    if not isinstance(rgb,np.ndarray) or rgb.ndim!=3 or rgb.shape[2]<3 or rgb.shape[0]<1:return None
    if len(model.get('icons') or ())!=24:return None
    try:scores=_scores(rgb,model)
    except (TypeError,ValueError,KeyError):return None
    if not scores:return None
    (score,key,asp),(runner,*_)=scores[:2]
    if not np.isfinite(score+runner) or score<0.70 or score-runner<0.20:return None
    return dict(game=2,weapon=key,aspect=asp,score=score,margin=round(score-runner,4))
