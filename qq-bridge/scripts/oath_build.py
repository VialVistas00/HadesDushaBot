"""Read local Hades II metadata and GUI atlas in memory; emit projections only."""
from pathlib import Path
import os,sys,re,struct,json
from collections import defaultdict
import lz4.block
from PIL import Image
import numpy as np

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'src'))
import oath_icons as oi
ROOT=BASE/'state/revision'
CONTENT=Path(os.environ.get('HADES2_CONTENT',Path(os.environ.get('STEAM_COMMON','D:/Steam/steamapps/common'))/'Hades II/Content'))
def metadata():
    def read(f):return (CONTENT/f).read_text('utf-8-sig')
    meta=read('Scripts/MetaUpgradeData.lua')
    text=read('Game/Text/zh-CN/TraitText.zh-CN.sjson')
    anim=read('Game/Animations/GUI_Screens_VFX.sjson')
    shrine=read('Scripts/ShrineData.lua')
    color=read('Scripts/ColorData.lua')
    names=[];levels=[];files=[];palette=[]
    for key in re.findall(r'"(\w+ShrineUpgrade)"',shrine.split('ShrineUpgradeOrder =',1)[1].split('}',1)[0]):
        block=meta.split('\n\t'+key+' =',1)[1].split('\n\t},',1)[0]
        block=re.sub(r'--[^\n]*','',block)
        icon=re.search(r'Icon = "(.+?)"',block)[1]
        name=re.search(r'Id = "'+key+r'"[^{]+?DisplayName = "([^"]+)"',text)[1]
        files.append(re.search(r'Name = "'+icon+r'"[^{}]*?FilePath = "([^"]+)"',anim)[1])
        names.append(name)
        levels.append(list(map(int,re.findall(r'\bPoints\s*=\s*(\d+)',block))))
    for rarity in ['Common','Rare','Epic','Heroic']:
        row=re.search('BoonPatch'+rarity+r'\s*=\s*\{([^}]+)',color)[1]
        palette.append(list(map(int,re.findall(r'\d+',row)[:3])))
    assert len(names)==len(set(files))==17 and all(0<len(v)<=4 for v in levels)
    assert all(re.fullmatch('[一-龥]{2}之誓',n) for n in names)
    for rank,roman in enumerate(('I','II','III','IV'),1):
        assert re.search(r'Id = "ShrineLevel'+str(rank)+r'"\s+DisplayName = "等级 '+roman+'"',text)
    return names,levels,files,palette

def atlas(wanted):
    directory=CONTENT/'Packages/1080p'
    blob=(directory/'GUI.pkg_manifest').read_bytes(); pending={}; references=defaultdict(dict)
    for m in re.finditer(rb'GUI\\[ -~]{4,}|(?:bin|\.\.\\Temp)\\Win\\Atlases\\[ -~]+',blob):
        k=m[0].decode()
        if k.startswith(('bin','..')):
            if pending:references[k].update(pending)
            pending={}
        elif k in wanted:pending[k]=struct.unpack_from('>8Iff',blob,m.end())
    sprites={}
    with (directory/'GUI.pkg').open('rb') as f:
        f.read(4)
        while len(sprites)<len(wanted):
            head=f.read(5)
            if len(head)<5 or head[0]!=1:break
            data=lz4.block.decompress(f.read(int.from_bytes(head[1:],'big')),uncompressed_size=70*1024*1024)
            i=0
            while i<len(data)-5 and data[i]==173:
                n=data[i+1]; key=data[i+2:i+2+n].decode()
                off=i+6+n; i=off+int.from_bytes(data[off-4:off],'big')
                if key not in references:continue
                fmt,w,h,_,length=struct.unpack_from('<5I',data,off+10)
                pixels=data[off+30:off+30+length]
                codec=() if fmt==0 else ('bcn',{28:7,6:3}[fmt])
                texture=Image.frombytes('RGBA',(w,h),pixels,*codec)
                for name,(x,y,cw,ch,l,t,pw,ph,sx,sy) in references[key].items():
                    im=Image.new('RGBA',(pw,ph))
                    im.paste(texture.crop((x,y,x+cw,y+ch)).resize((round(cw*sx),round(ch*sy))),(l,t))
                    sprites[name]=im
    if set(wanted)!=set(sprites):raise ValueError('incomplete GUI atlas')
    return [sprites[k] for k in wanted]

def assets():
    names,levels,files,palette=metadata()
    paths=files+[r'GUI\Screens\Shrine\Pip'+n for n in ['Unfilled','Filled01','Filled02','Filled03','Filled04']]
    images=atlas(paths)
    return names,levels,palette,images[:17],images[17:]

def sprite(img,w,bg=0):
    data=np.asarray(img.resize((w,round(w*img.height/img.width)),Image.Resampling.LANCZOS),dtype='f')
    return np.clip(data[:,:,:3]+bg*(1-data[:,:,3:]/255),0,255).astype('uint8')

def build(data):
    names,costs,palette,imgs,pips=data
    desc=[]
    for im in imgs:
        feat=oi._icon(sprite(im,36))
        desc.append(np.rint(feat*360).clip(-127,127).astype(int).tolist())
    return {'schema':3,'names':names,'costs':costs,'palette':palette,'projections':desc}

if __name__=='__main__':
    result=build(assets())
    (ROOT/'oath-icons.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
    print('icons',len(result['names']),'levels',sum(map(len,result['costs'])))
