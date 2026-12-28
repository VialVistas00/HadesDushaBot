"""Build anonymous visual feature descriptors from local Hades II card sprites.
Requires Pillow, lz4 and numpy at build time only. Original art is not written."""
from pathlib import Path
import io,json,os,re,struct,sys,hashlib
import numpy as np,lz4.block
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.getenv('STEAM_COMMON','D:/Steam/steamapps/common'))/'Hades II/Content'
OUT=ROOT/'state/revision'
sys.path.insert(0,str(ROOT/'src'))
def read(p):return (BASE/p).read_text('utf-8-sig')
def cards():
    data=read('Scripts/MetaUpgradeData.lua')
    names=read('Game/Text/zh-CN/TraitText.zh-CN.sjson')
    anime=read('Game/Animations/GUI_Screens_VFX.sjson')
    order=re.findall(r'"(\w+)"',data.split('MetaUpgradeSaveLayoutData')[0])
    assert len(order)==25 and len(set(order))==25
    pack=BASE/'Packages/1080p'
    meta=(pack/'GUI.pkg_manifest').read_bytes()
    selected={}
    labels=[]
    for i,id in enumerate(order):
        key=re.search(r'^\s*'+id+r'\s*=.*?Image = "(CardArt_\d+)"',data,re.M|re.S)[1]
        name=re.search(r'Id = "'+id+r'"[^}]*?DisplayName = "([^"]+)"',names)[1]
        labels.append((id,name,key))
        for j,suffix in enumerate(['','_Inactive']):
            sprite=re.search(r'Name = "'+key+suffix+r'"[^}]*?FilePath = "([^"]+)"',anime)[1]
            matches=[]
            for m in re.finditer(re.escape(sprite.encode())+rb'(?=\x00)',meta,re.I):
                x,y,w,h,ox,oy,ow,oh,sx,sy,rot=struct.unpack_from('>8IffB',meta,m.end())
                if rot!=0 or (ow,oh)!=(810,1260):continue
                atlas=re.search(rb'Temp\\Win\\Atlases\\GUI_[a-zA-Z0-9]+',meta[m.end():])[0]
                matches.append((w,h,atlas,x,y,ox,oy,ow,oh,sx,sy))
            assert matches,(name,sprite)
            w,h,atlas,x,y,ox,oy,ow,oh,sx,sy=max(matches)
            selected.setdefault(atlas,[]).append((i,j,x,y,w,h,ox,oy,ow,oh,sx,sy))
    art={}
    with (pack/'GUI.pkg').open('rb') as f:
        f.seek(4)
        while selected and f.read(1)==b'\x01':
            size=int.from_bytes(f.read(4),'big')
            block=lz4.block.decompress(f.read(size),uncompressed_size=36*1024*1024)
            for atlas in list(selected):
                at=block.find(atlas)
                if at<0:continue
                offset=block.index(b'XNBw',at+len(atlas))
                fmt,width,height,levels,n=struct.unpack_from('<5I',block,offset+10)
                assert fmt==28 and n==width*height
                img=Image.frombytes('RGBA',(width,height),block[offset+30:offset+30+n],'bcn',(7,'BC7'))
                for i,j,x,y,w,h,ox,oy,ow,oh,sx,sy in selected.pop(atlas):
                    panel=Image.new('RGB',(round(ow/sx),round(oh/sy)))
                    panel.paste(img.crop((x,y,x+w,y+h)),(ox,oy))
                    art[i,j]=panel.resize((162,252),Image.Resampling.LANCZOS)
    assert len(art)==50
    return labels,art

def build(labels,art):
    import arcana_icons as ai
    entries=[]
    meta=read('Scripts/MetaUpgradeData.lua')
    def cost(key):
        entry=re.search(r'^\s*'+key+r'\s*=.*?(?=^\t\},)',meta,re.M|re.S)[0]
        val=re.search(r'^\s*Cost = (\d+),',entry,re.M)
        if val:return int(val[1])
        return cost(re.search(r'InheritFrom = \{ "(\w+)"',entry)[1])
    for i,(key,name,sprite) in enumerate(labels):
        a=art[i,0].resize((15,23),Image.Resampling.BILINEAR)
        f=ai._feature(np.array(a)[None])[0]
        inactive=art[i,1].resize((15,23),Image.Resampling.BILINEAR)
        d=ai._feature(np.array(inactive)[None])[0]
        entries.append(dict(name=name,key=key,art=sprite,cost=cost(key),descriptor=np.rint(f*600).astype(int).tolist(),
                            dim=np.rint(d*600).astype(int).tolist()))
    return dict(schema='arcana-1',cards=entries)

def synthetic(art,mode='tray',ids=None,size=(1920,1080),active=None):
    """Return an in-memory PIL test page. IDs and active indices are zero based."""
    from PIL import ImageDraw
    if ids is None:ids=[0,2,4,6,8,9,12,15,19,23] if mode=='tray' else list(range(25))
    active=set(active if active is not None else ids[::2])
    w,h=size
    z=int(mode[-1]) if mode[-1].isdigit() else 5
    stage=Image.new('RGB',(1920,1080),(15,26,43))
    for idx,ident in enumerate(ids):
        if mode=='tray':
            x=70+idx//5*(100 if len(ids)<21 else 88)
            y=210+idx%5*135
            fw,fh=85,132
            charged=True
        else:
            if ident//5>=z or ident%5>=z:continue
            factor=5/z
            x=round((112+ident%5*120)*factor)
            y=round((170-25*(5-z)/2+ident//5*175)*factor)
            fw,fh=round(112*factor),round(175*factor)
            charged=ident in active
        img=art[ident,0 if charged or mode=='upgrade' else 1].resize((fw,fh),Image.Resampling.LANCZOS)
        stage.paste(img,(round(x-fw/2),round(y-fh/2)))
        draw=ImageDraw.Draw(stage)
        if mode!='tray':
            xx,yy=x+round(fw*.30),y-round(fh*.395)
            draw.ellipse((xx-13,yy-13,xx+13,yy+13),fill=(20,20,20))
            c=(144,238,144) if charged and mode!='upgrade' else (235,235,235)
            draw.line((xx,yy-7,xx,yy+7),fill=c,width=4)
            draw.line((xx-4,yy+7,xx+4,yy+7),fill=c,width=3)
        else:
            draw.ellipse((x-35,y-62,x-19,y-45),fill=(55,55,15))
    scale=min(w/1920,h/1080)
    page=Image.new('RGB',(w,h),(0,0,0))
    small=stage.resize((round(1920*scale),round(1080*scale)),Image.Resampling.LANCZOS)
    pos=(0,h-small.height) if mode=='tray' else ((w-small.width)//2,(h-small.height)//2)
    page.paste(small,pos)
    return page

def save(name,data):
    OUT.mkdir(parents=True,exist_ok=True)
    p=OUT/name
    p.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    labels,art=cards()
    model=build(labels,art)
    save('arcana-icons.json',model)
    print(len(labels),'card classes')
