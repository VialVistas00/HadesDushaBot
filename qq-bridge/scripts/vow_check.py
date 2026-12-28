"""Check layout rejection, per-run holdout, masked inputs and anonymous backfill."""
from vow_build import *
from time import perf_counter

def save(name,data):
    (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),'utf8')
def key(row):return row['game'],row['level'],row['time']
def verify(model):
    begin=perf_counter()
    random=np.random.default_rng(10)
    results={};counters={'training':Counter(),'heldout':Counter()};masks=Counter()
    train_runs={key(by_id[i]) for i in train}
    for i,rec in by_id.items():
        if rec['game']!=2:continue
        bucket=counters['training' if i in train else 'heldout']
        if i not in train:assert key(rec) not in train_runs
        bucket['frames']+=1
        rgb=read(i)
        r=v.recognize(rgb,model)
        results[i]=r
        bucket['layout']+=int(r['layout'])
        bucket['readable_grasp']+=int(i in truth)
        if r['arcana']:
            assert r['arcana']=='已用悟性'+str(truth[i]),i
            bucket['grasp_predictions']+=1
        if i in truth and rec['level']!=None:bucket['readable_fear']+=1
        if r['fear']!=None:
            assert r['fear']==rec['level'],i
            bucket['fear_predictions']+=1
        if i!=1923:assert not r['pact'],i
        else:assert r['pact'] and len(r['pact'].split('、'))==5
        if not r['layout']:continue
        h,w=rgb.shape[:2];s=min(h/1080,w/1920)
        strip=rgb.copy();strip[:int(240*s),:int(430*s)]=0
        assert not v.recognize(strip,model)['layout']
        masks['hidden_tabs_rejected']+=1
        strip=rgb.copy();strip[:int(215*s),int(w/2-150*s):int(w/2+150*s)]=0
        assert not v.recognize(strip,model)['layout']
        masks['hidden_titles_rejected']+=1
        if i==1923:
            for y in (120,202,285,367,450):
                strip=rgb.copy();strip[y-18:y+18,850:926]=0
                assert not v.recognize(strip,model)['pact']
                masks['hidden_vow_levels_rejected']+=1
    # Negative controls are a mix of game I, synthetic frame noise, blank UI.
    controls=[x for x in index if x['game']==1][:30]
    for x in controls:
        assert not v.recognize(read(x['alias']),model)['layout']
    for im in [np.zeros((1080,1920,3),dtype=np.uint8),random.integers(0,256,(1080,1920,3),dtype=np.uint8)]:
        assert not v.recognize(im,model)['layout']
    masks['game1_rejected']=len(controls)
    masks['blank_or_noise_rejected']=2
    refs=defaultdict(list)
    for i in results:refs[key(by_id[i])].append(i)
    records=json.loads((BASE/'state/vision/runs.json').read_text('utf8'))['runs']
    backfill=[]
    for (game,level,time),ids in refs.items():
        if not time:continue
        prior=[x for x in records if key(x)==(game,level,time)]
        if len(prior)!=1:continue
        row=prior[0]
        entry={k:row[k] for k in ('game','level','time','weapon','aspect')}
        entry.update(pact='',arcana='',fixes=[])
        for field in ('arcana','pact'):
            visible={results[x][field] for x in ids if results[x][field]}
            if len(visible)!=1:continue
            answer=next(iter(visible))
            if not row.get(field):entry[field]=answer
            elif field=='pact' and 1923 in ids and row[field]!=answer:
                entry['fixes'].append(dict(field=field,before=row[field],after=answer))
        if entry['fixes'] or entry['arcana'] or entry['pact']:backfill.append(entry)
    summary=dict(counters,controls=masks,backfill=len(backfill),unknown_level=sum(x['level']==None for x in backfill),
                 corrections=sum(len(x['fixes']) for x in backfill),elapsed_ms=round((perf_counter()-begin)*1000))
    summary['notes']=[
        '青色手掌是阿卡那已用悟性，非卡牌张数或悟性上限；不能反推出具体牌名。紫色图标只读恐惧数，不反推誓约明细。',
        '本机 RunClearLogic.lua:84、TraitTrayData.lua:49、136、157、HUDData.lua:168、191、HelpText.zh-CN.sjson:9948、MetaUpgradeCardScreenLogic.lua:763–770。',
        '誓约明细唯一样本为同局的第二张截图。仅接收实测五行名称和 II 等级同时可读的布局，未做独立正例泛化验证。',
        '按局隔离训练/留出。控制样本另含 30 张一代图片、空图、噪声图和局部遮挡。数字按原图人工逐项核对。未辨清则留空。',
        '旧记录修订对照 TraitText.zh-CN.sjson:1231、1296、1283、1399、1352，逐行核对等级。']
    save('vow-metrics.json',summary)
    save('vow-backfill.json',backfill)
    print({k:v for k,v in summary.items() if k!='notes'})
if __name__=='__main__':
 model=make()
 save('vow-icons.json',model)
 verify(json.loads((ROOT/'vow-icons.json').read_text('utf8')))
