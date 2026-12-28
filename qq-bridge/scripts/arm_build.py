"""Local Hades II aspect icon reference builder and replay checks (Pillow/lz4 required)."""
from pathlib import Path
import sys,re,struct,json,os,io
import numpy as np,lz4.block
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.getenv('STEAM_COMMON','D:/Steam/steamapps/common'))/'Hades II/Content'
FOLDER=ROOT/'state/revision'
sys.path.insert(0,str(ROOT/'src'))
def read(p):return (BASE/p).read_text('utf-8-sig')
def references():
    order=re.findall(r'"(\w+Aspect)"','\n'.join(read('Scripts/WeaponUpgradeData.lua').splitlines()[55:94]))
    assert len(order)==24
    traits=read('Scripts/TraitData_Aspect.lua')
    labels=read('Game/Text/zh-CN/TraitText.zh-CN.sjson')
    anim=read('Game/Animations/GUI_Boons_VFX.sjson')
    base=BASE/'Packages/1080p'
    meta=(base/'GUI.pkg_manifest').read_bytes()
    selected={}
    for j,trait in enumerate(order):
        tag='杖刀炬斧骷黑'[j//4]+str(1+j%4)
        aspect=re.search('Id = "'+trait+r'"[^}]*?DisplayName = "([^"]+)"',labels)[1]
        icon=re.search(r'^\s*'+trait+r'\s*=.*?Icon = "([^"]+)"',traits,re.M|re.S)[1]
        sprite=re.search('Name = "'+icon+r'"[^}]*?FilePath = "([^"]+)"',anim)[1]
        variants=[]
        for e in re.finditer(re.escape(sprite.encode()),meta):
            x,y,w,h,ox,oy,_,_,fx,fy,rotation=struct.unpack_from('>8IffB',meta,e.end())
            atlas=re.search(rb'Temp\\Win\\Atlases\\GUI_[a-zA-Z0-9]+',meta[e.end():])[0]
            if not rotation:variants.append((w,atlas,x,y,h))
        w,atlas,x,y,h=max(variants)
        selected.setdefault(atlas,[]).append((tag,aspect,icon,x,y,w,h))
    result=[]
    with (base/'GUI.pkg').open('rb') as f:
        f.seek(4)
        while f.read(1)==b'\x01' and selected:
            size=int.from_bytes(f.read(4),'big')
            data=lz4.block.decompress(f.read(size),uncompressed_size=36*1024*1024)
            for atlas in list(selected):
                at=data.find(atlas)
                if at<0:continue
                xnb=data.index(b'XNBw',at+len(atlas))
                fmt,w,h,levels,n=struct.unpack_from('<5I',data,xnb+10)
                assert fmt==28 and w*h==n
                im=Image.frombytes('RGBA',(w,h),data[xnb+30:xnb+30+n],'bcn',(7,'BC7'))
                for tag,aspect,icon,x,y,cw,ch in selected.pop(atlas):
                    result.append((tag,aspect,icon,im.crop((x,y,x+cw,y+ch))))
    assert len(result)==24
    return result
def corpus():
    return [r for r in json.loads((FOLDER/'pact-image-index.LOCAL.json').read_text('utf-8-sig')) if r.get('game')==2]
def run():
    import arm_icons as ai
    from collections import Counter
    icons=[]
    for tag,name,key,im in references():
        a=np.asarray(im.convert('RGB').resize((16,16),Image.Resampling.BILINEAR))
        desc=ai.feature(a[None])[0]
        icons.append(dict(weapon=tag,aspect=name,data=np.rint(desc*500).astype(int).tolist()))
    model=dict(schema=1,icons=icons)
    def save(name,data):
        (FOLDER/name).write_text(json.dumps(data,ensure_ascii=False),'utf8')
    # Each nonempty reference here is the manually inspected first icon on
    # that review sheet. These are replay checks, not an independent test set.
    expected={48:'杖1',226:'杖1',280:'斧4',287:'刀1',1500:'刀1',1577:'黑4',1761:'斧3',1902:'刀1',
              2455:'杖2',2464:'杖2',3203:'杖1',3380:'刀3',3882:'杖1',4242:'黑1',4455:'杖1',
              1772:'炬1',2952:'杖1',3261:'杖1',4860:'杖1',276:'骷2'}
    probed=corpus()
    assert len(probed)==25
    matched=[];metrics=Counter();reasons=Counter();robust=Counter()
    identities={};conflicts=set()
    for r in probed:
        with Image.open(r['path']) as original:
            rgb=original.convert('RGB')
        a=np.asarray(rgb)
        hit=ai.recognize(a,model)
        key=expected.get(r['alias'])
        if hit:metrics['recognized']+=1
        elif key:metrics['missedVisible']+=1
        else:metrics['abstainedUnclear']+=1
        if hit and hit['weapon']!=key:metrics['wrong']+=1
        if hit and r.get('aspect'):
            metrics['existingAspectMatches' if r['aspect']==hit['aspect'] else 'existingAspectConflicts']+=1
        # Replay lower resolution and compression. Shift the tray sideways by
        # one column to present a non-aspect icon in the sampled first slot.
        for size in [960,1280]:
            im=rgb.resize((size,round(size*rgb.height/rgb.width)),Image.Resampling.LANCZOS)
            buf=io.BytesIO();im.save(buf,'JPEG',quality=80);buf.seek(0)
            decoded=np.array(Image.open(buf).convert('RGB'))
            alt=ai.recognize(decoded,model)
            robust['jpegTrials']+=1
            if alt:robust['jpegRecognized']+=1
            if alt and alt['weapon']!=key:robust['jpegWrong']+=1
            offset=round(95*min(size/1920,im.height/1080))
            robust['shiftedTrials']+=1
            if ai.recognize(np.roll(decoded,-offset,axis=1),model):robust['shiftedAccepted']+=1
        if not hit:
            reasons['noMatch']+=1;continue
        if not r.get('time'):
            reasons['noTime']+=1;continue
        if (r.get('aspect') and r['aspect']!=hit['aspect']) or (r.get('weapon') and r['weapon']!=hit['weapon']):
            reasons['labelConflict']+=1;continue
        # An unidentified companion page may show the same run with a different tab.
        marker=(2,r['time'])
        same=[s for s in probed if s['time']==r['time']]
        if len({s['level'] for s in same})>1:conflicts.add(marker);continue
        if marker in identities and identities[marker]!=hit['weapon']:conflicts.add(marker);continue
        if marker in identities:continue
        identities[marker]=hit['weapon']
        matched.append(dict(game=2,level=r['level'],time=r['time'],weapon=r.get('weapon',''),
                          aspect=r.get('aspect',''),iconWeapon=hit['weapon'],iconAspect=hit['aspect'],
                          score=hit['score'],margin=hit['margin']))
    matched=[r for r in matched if (2,r['time']) not in conflicts]
    metrics.update(screens=len(probed),runs=len(set(x['time'] for x in probed)),backfilled=len(matched),
                   nullLevels=sum(r['level'] is None for r in matched),conflicts=len(conflicts))
    for k in ['wrong','existingAspectConflicts','missedVisible']:metrics[k]+=0
    for k in ['jpegWrong','shiftedAccepted']:robust[k]+=0
    report=dict(metrics=metrics,stress=robust,skipped=reasons,
                lowestScore=min(r['score'] for r in matched),lowestMargin=min(r['margin'] for r in matched),
                thresholds=dict(score=0.70,margin=0.20),
                scope='Replay of 25 Hades II pages, not an independent accuracy estimate. Use uncropped 960px+ frames only.',
                sources=['Hades II/Content/Scripts/TraitTrayData.lua:34-37','Hades II/Content/Scripts/WeaponUpgradeData.lua:56-94',
                   'Hades II/Content/Scripts/TraitData_Aspect.lua','Hades II/Content/Game/Text/zh-CN/TraitText.zh-CN.sjson',
                   'Hades II/Content/Game/Animations/GUI_Boons_VFX.sjson','Hades II/Content/Packages/1080p/GUI.pkg_manifest'])
    assert not metrics['wrong'] and not metrics['existingAspectConflicts']
    save('arm-icons.json',model)
    save('arm-backfill.json',matched)
    save('arm-metrics.json',report)
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    run()
