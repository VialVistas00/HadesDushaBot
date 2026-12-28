"""Anonymous checks on the authorized local candidate list and in-memory fixtures."""
from arcana_build import *
import arcana_icons as ai
from concurrent.futures import ThreadPoolExecutor
from collections import Counter

def local_scan(model):
    candidates=json.loads((OUT/'h2-candidates.LOCAL.json').read_text('utf-8-sig'))
    def check(path):
        try:
            with Image.open(path) as im:
                im.draft('RGB',(900,500))
                if im.width*im.height>32000000:return 'large'
                a=np.asarray(im.convert('RGB'))
            result=ai.recognize(a,model)
            return result if result['layout'] else None
        except (OSError,ValueError,Image.DecompressionBombError):return 'invalid'
    stats=Counter(total=len(candidates)); found=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for index,v in enumerate(pool.map(check,candidates)):
            if index and index%120==0:print('processed',index,flush=True)
            if isinstance(v,str):stats[v]+=1
            elif v:
                stats[v['page']]+=1
                found.append((index,v))
            else:stats['no_match']+=1
    return dict(counts=stats,identified=len(found)),found

def verify(model,art):
    def jpeg(im):
        buf=io.BytesIO();im.save(buf,'JPEG',quality=84);buf.seek(0)
        return Image.open(buf).convert('RGB')
    names=[v['name'] for v in model['cards']]
    count=Counter()
    def check(image,visible,active,mode):
        d=ai.recognize(np.array(image),model)
        got=set(d['cards']);lit=set(d['active'])
        count['frames']+=1
        count['matchedLayouts']+=int(d['mode']==mode)
        count['expectedCards']+=len(visible)
        count['recognizedCards']+=len(got & visible)
        count['incorrectCards']+=len(got-visible)
        count['expectedActive']+=len(active)
        count['recognizedActive']+=len(lit & active)
        count['incorrectActive']+=len(lit-active)
    for (index,inactive),im in art.items():
        check(im,{names[index]},set(),'')
    singles=dict(count);count.clear()
    for w,h in [(1920,1080),(1280,720),(960,540),(1600,1000),(2560,1080)]:
        for mode in ['altar','altar4','altar3','upgrade','tray','tray21']:
            tray=mode.startswith('tray')
            z=3 if mode=='altar3' else 4 if mode=='altar4' else 5
            ids=[i for i in range(25) if i%5<z and i//5<z]
            if mode=='tray':ids=[0,2,4,6,7,8,11,12,13,18,23]
            if mode=='tray21':ids=[i for i in ids if i not in [3,9,15,24]]
            lit=ids if tray else [] if mode=='upgrade' else [i for i in ids if i in (0,1,2,3,4,5,6,8,11,12,13,18,23)]
            frame=synthetic(art,'tray' if tray else mode,ids=ids,active=lit,size=(w,h))
            for im in (frame,jpeg(frame)):
                check(im,{names[i] for i in ids},{names[i] for i in lit},'tray' if tray else 'altar')
    grids=dict(count);count.clear()
    for size in [(1280,720),(1920,1080)]:
        check(synthetic(art,mode='altar',active=[],size=size),set(names),set(),'altar')
        check(synthetic(art,mode='upgrade',size=size),set(names),set(),'altar')
    blank=dict(count)
    assert not any(v['incorrectActive'] or v['incorrectCards'] for v in [singles,grids,blank])
    return dict(singleTemplates=singles,layouts=grids,allInactiveOrUpgrading=blank)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    labels,art=cards()
    model=json.loads((OUT/'arcana-icons.json').read_text('utf8'))
    assert model==build(labels,art)
    synth=verify(model,art)
    print(synth,flush=True)
    metrics=dict(synthetic=synth,notes=[
        'Single-card and grid fixtures reuse local game art; not an independent accuracy estimate.',
        'Only equipped-tray and visible green cost plus active-border evidence can confirm active cards.',
        'Unreadable, locked, absent and obscured cards are not declared inactive.',
        'Original game sprites and local screenshots are not included in the model.'],
        sources=['Scripts/MetaUpgradeData.lua:1-8','Scripts/MetaUpgradeCardScreenData.lua:6-15',
          'Scripts/MetaUpgradeCardScreenLogic.lua:232-243,486-506','Scripts/TraitTrayData.lua:135-153',
          'Scripts/TraitTrayLogic.lua:529-638','Scripts/ColorData.lua:96','Game/Text/zh-CN/TraitText.zh-CN.sjson',
          'Game/Animations/GUI_Screens_VFX.sjson:1754-2056','Packages/1080p/GUI.pkg_manifest'])
    if (OUT/'h2-candidates.LOCAL.json').exists() and '--synthetic-only' not in sys.argv:
        stats,found=local_scan(model)
        print(stats,flush=True)
        metrics['realScan']=stats
        present=json.loads((OUT/'h2-candidates.LOCAL.json').read_text('utf-8-sig'))
        if len(present)==588 and any(n==96 for n,hit in found):
            expected=[1,2,3,4,5,6,7,9,12,13,14,19,24]
            active=[labels[i-1][1] for i in expected]
            with Image.open(present[96]) as im:
                im=im.convert('RGB');trials=0
                for w in [im.width,1920,1440,1280,1024,960,800]:
                    page=im.resize((w,round(w*im.height/im.width)),Image.Resampling.LANCZOS)
                    r=ai.recognize(np.asarray(page),model)
                    if r['mode']=='altar' and r['active']==active and r['cards']==[l[1] for l in labels]:
                        trials+=1
            metrics['realReplay']=dict(reviewedScreens=1,resizes=7,exactMatches=trials,
                expectedActive=active,visibleCount=25,expectedGrasp=30,
                limitation='One manually reviewed altar screen used to tune and replay. No confirmed tray example in this pool.')
            print(metrics['realReplay'],flush=True)
    save('arcana-metrics.json',metrics)
