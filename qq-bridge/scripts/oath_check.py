"""Local-only synthetic test generator. No screenshots are exported."""
import io,functools,random,time
from collections import Counter
from PIL import ImageDraw,ImageFont
from oath_build import *

@functools.lru_cache(maxsize=1)
def _art():
    names,costs,colors,icons,pips=assets()
    font=CONTENT/'Fonts/ttf/NotoSansCJKsc-Medium.otf'
    return names,costs,colors,icons,pips,font

def synthetic(mode='tray',rows=None,*,size=(1920,1080),seed=0,quality=95,conceal=None,closed=False):
    """Return an RGB uint8 ndarray. rows is a mapping of ZERO-based shrine
    order to one-based ranks. No event labels or nicknames are rendered."""
    names,costs,colors,icons,pips,font=_art()
    if rows is None:rows={0:1,2:2,4:3,13:4,14:1}
    rng=random.Random(seed)
    im=Image.new('RGB',(1920,1080),tuple(rng.randint(6,24) for _ in range(3)))
    draw=ImageDraw.Draw(im)
    def paste(img,x,y,scale):
        side=round(scale*img.width)
        tile=img.resize((side,round(img.height*scale)),rng.choice([Image.Resampling.BICUBIC,Image.Resampling.LANCZOS]))
        im.paste(tile,(round(x-tile.width/2),round(y-tile.height/2)),tile)
    if mode=='tray':
        draw.rounded_rectangle((297,81,400,131),radius=8,fill=(25,147,158) if not closed else (12,19,26))
        draw.ellipse((319,92,345,120),fill=(103,60,230))
        for j,i in enumerate(sorted(rows)):
            x=65+(j%4)*120;y=480+(j//4)*80
            draw.rounded_rectangle((x-58,y-37,x+57,y+34),10,fill=(220,222,202))
            if not (conceal=='left' and not j):paste(icons[i],x,y,.4)
        n=len(rows);step=230 if n<=3 else 494/(n-1)
        for j,(i,r) in enumerate(rows.items()):
            y=180+round(step*j)
            draw.rounded_rectangle((491,y-40,1460,y+step-46),10,fill=(9,11,16),outline=(45,83,90))
            if not (conceal=='icon' and not j):paste(icons[i],523,y,.28)
            color=tuple(colors[r-1])
            draw.text((550,y),names[i],font=ImageFont.truetype(str(font),32),fill=color,anchor='lm')
            if not (conceal=='rank' and not j):
                g=1 if conceal=='conflict' and not j else r
                draw.text((1379,y+5),'等级 '+('I','II','III','IV')[g-1],
                          font=ImageFont.truetype(str(font),34),fill=color,anchor='rm')
    elif mode=='shrine':
        for i,r in rows.items():
            x=805+(i%4)*188+(318 if i==16 else 0)
            y=95+(i//4)*116
            draw.rounded_rectangle((x-90,y-48,x+90,y+48),15,fill=(95,74,64))
            paste(icons[i],x-68,y-5,.4)
            for j in range(len(costs[i])):
                if conceal=='pip' and j==0:continue
                paste(pips[j+1 if j<r else 0],x-22+j*26,y+14,.48)
    else:raise ValueError('unknown mode')
    im=im.resize(size,Image.Resampling.LANCZOS)
    buf=io.BytesIO();im.save(buf,'JPEG',quality=quality)
    return np.array(Image.open(io.BytesIO(buf.getvalue())).convert('RGB'))

def evaluate_synthetic(model):
    names,costs,_,_,_,_=_art();out={}
    for mode in ['tray','shrine']:
        rng=random.Random(101)
        pool=[(i,r) for i,c in enumerate(costs) for r in range(1,len(c)+1)]
        totals=Counter();pairs=set();wrong=[]
        for j in range(75):
            i,r=pool[j%len(pool)]
            count=(j%8)+1 if mode=='tray' else 4+j%14
            others=rng.sample([k for k in range(17) if k!=i],count-1)
            rows={i:r,**{k:rng.randint(1,len(costs[k])) for k in others}}
            if mode=='tray':
                # Mimic sorting by rank. Vary positions instead of leaving
                # the same synthetic row first in every fixture.
                rows=dict(sorted(rows.items(),key=lambda kv:-kv[1]))
            width=(1280,1600,1920,2560)[j%4]
            im=synthetic(mode,rows,size=(width,width*9//16),seed=j,quality=82+j%16)
            result=oi.recognize(im,model)
            expected={names[i]:r for i,r in rows.items()}
            totals['frames']+=1
            totals['readable']+=len(rows)
            totals['accepted']+=int(result['layout'])
            if result['layout']:assert result['mode']==mode
            for label,rank in result['slots'].items():
                totals['predictions']+=1
                if expected.get(label)!=rank:wrong.append((j,label,rank,expected.get(label)))
                else:
                    totals['correct']+=1
                    pairs.add((label,rank))
            totals['exact_frames']+=int(expected==result['slots'])
        out[mode]=dict(totals,distinct_correct_name_ranks=len(pairs),errors=len(wrong))
        print(mode,out[mode],'wrong',wrong[:6],flush=True)
        if wrong:raise AssertionError('unexpected synthetic assignment')
    return out

def controls(model):
    first='护身之誓'
    vals={}
    for mode in ('left','icon','rank','conflict'):
        r=oi.recognize(synthetic(rows={2:2,4:3,6:1},conceal=mode),model)
        assert first not in r['slots'],mode
        vals[mode]=True
    for mode in ('tray','shrine'):
        r=oi.recognize(synthetic(mode,closed=True,conceal='pip'),model)
        assert not r['layout'],mode
        vals['blocked_'+mode]=True
    # Vow of Bitterness has only one rank. Never admit even a visually
    # plausible over-max combination.
    r=oi.recognize(synthetic(rows={11:3}),model)
    assert not r['slots']
    vals['blocked_rank_over_max']=True
    return vals

def corpus(model):
    paths=json.loads((ROOT/'h2-candidates.LOCAL.json').read_text('utf8'))
    references=json.loads((ROOT/'pact-image-index.LOCAL.json').read_text('utf8'))
    pos=next(Path(x['path']).resolve() for x in references if x['alias']==1923)
    expected={'躁乱之誓':2,'猖獗之誓':2,'缠怨之誓':2,'尖牙之誓':2,'傲慢之誓':2}
    scans=Counter()
    for path in paths:
        target=Path(path).resolve()==pos
        scans['images']+=1
        with Image.open(path) as im:
            if im.width<1040 or im.height<585:
                scans['size_reject']+=1
                continue
            result=oi.recognize(np.asarray(im.convert('RGB')),model)
        if target:
            assert result['slots']==expected and result['mode']=='tray'
            scans['positive']+=1
            scans['real_slots_correct']+=len(result['slots'])
        elif result['layout']:scans['other_hits']+=1
        else:scans['other_reject']+=1
    print('corpus',scans,flush=True)
    assert scans['positive']==1 and not scans['other_hits']
    return dict(scans,other_hits=scans['other_hits'])

def main():
    model=json.loads((ROOT/'oath-icons.json').read_text('utf8'))
    result={'schema':3,'vows':len(model['names']),'levels':sum(map(len,model['costs'])),
            'controls':controls(model),'synthetic':evaluate_synthetic(model),'observed':corpus(model),
            'notes':['游戏图集用于生成投影，不从实际截图提取模板。合成图与模板共享同一游戏资源，分辨率和等级组合独立。',
                     '实际群图仅一张可见誓约页，五项均为 II 级。其余宽图未检出其它展开誓约；不可据此推算其它布局上的真实精度。',
                     'mode=shrine 只检测设置画面，暂缺真实正例，禁止当作通关证据。',
                     'mode=tray 仍需上游核实通关。只列出左栏和中央图标一致且名称及等级颜色、数字清晰的项目。']}
    (ROOT/'oath-metrics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':main()
