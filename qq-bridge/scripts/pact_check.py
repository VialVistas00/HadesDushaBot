"""Offline regression for Hades I icon recognition. No network or GPU use."""
from pact_build import *
# Independent hall samples selected at fixed intervals. -31 is the exact
# duplicate of -32 in the development split and was omitted before scoring.
FINAL={
 -5:'4221202 1011121110',
 -13:'4120201 1111121111',
 -22:'4220101 1111121121',
 -40:'4220111 1111111121',
 -49:'4120201 1111111111',
 -59:'4120221 1111111111',
 -67:'4120201 1112121111', # rechecked: green +5%, originally transcribed as +40%
 -76:'4120201 1111121111',
 -85:'4120201 1111121121',
 -94:'4120201 1111121111',
 -103:'4120201 1111111111',
 -112:'4120011 1111121111',
 -121:'3222212 1211120000',
 -130:'4220212 1112121121',
 -139:'4120201 1111121111',
 -148:'4120201 1212121121',
 -157:'4223212 1110000000',
 -166:'4123222 1110000000',
 -175:'4223221 1210000000',
 -184:'3020111 1212111121',
 -193:'4120201 1112111121',
 -202:'4220212 1112111121',
 -211:'4220101 1112111121',
 -220:'4222201 1112110000',
 -229:'4220221 2212111121',
 -238:'4222121 1212110000',
 -247:'4021122 2211211120',
 -256:'4220212 1211111121',
 -265:'4021121 2212111120',
 -274:'4120201 1111121111',
 -283:'4222211 1111120000',
 -292:'4120201 1111121111'
}
def identity(i):return hashlib.sha256(source(i).read_bytes()).hexdigest()
def negatives(model):
    records=[l.split('|') for l in (V/'verified.txt').read_text('utf8').splitlines() if l]
    cases={
        'hades_ii':[int(row[0].split(',')[0]) for row in records if row[1]=='2'],
        'hades_i_no_result':[-3,-188,-245,1945,2790,3102,3605,4471,12,18,53],
        'other':[134,278,3120,3534]
    }
    outcome={}
    for name,ids in cases.items():
        hits=[]
        for i in ids:
            result=reader.recognize(read(i),model)
            if result['mirror'] or result['pact']:hits.append(i)
        print(name,len(ids),hits)
        outcome[name]={'tested':len(ids),'false_accepted':len(hits)}
    return outcome
def occlusion(model):
    # Do not impute hidden slots. Keep global heat intact, remove just one slot.
    m=0;start=time.perf_counter()
    for i in (-193,-76,-175,-94):
        a=read(i)
        h,w=a.shape[:2]
        scale=min(w/1920,h/1080)
        def erase(a,b):
            x1,y1,x2,y2=b
            l,t,r,u=(int((w-1920*scale)/2+x1*scale),int((h-1080*scale)/2+y1*scale),
                     int((w-1920*scale)/2+x2*scale),int((h-1080*scale)/2+y2*scale))
            a[t:u,l:r]=0
        orig=reader.recognize(a,model)
        no_heat=a.copy()
        erase(no_heat,(70,30,150,79))
        assert orig==reader.recognize(no_heat,model)
        for k in orig['slots']:
            b=a.copy();erase(b,reader.SLOTS[k][:4])
            assert k not in reader.recognize(b,model)['slots'],k
            m+=1
        erase(a,(1300,60,1840,365))
        assert not reader.recognize(a,model)['layout']
    return dict(hidden_slots=m,heat_masks=4,missing_header=4,elapsed_ms=round(1000*(time.perf_counter()-start)))
def verify():
    model=build()
    assert len(set(map(identity,FINAL)))==len(FINAL)
    assert set(map(identity,FINAL)).isdisjoint(set(map(identity,TRAIN|HOLDOUT|HALL_TEST)))
    assert set(map(identity,TRAIN)).isdisjoint(set(map(identity,HOLDOUT|HALL_TEST)))
    stats={'templates':len(TRAIN),'supported_slots':len(reader.SLOTS),
        'notes':['按图片独立留出，非按玩家划分。可见槽位分母只含支持且激活的项目及可辨的未封镜图标。',
        '置信不足时整图或单槽拒判。每个读出的槽位按名称和数值精确匹配。',
        '名人堂编号 66（零起）初录错为双负面增伤40%，复看绿图标+5%后更正为每神增伤5%。未据此调整模板或阈值。']}
    for name,test in [('development',HOLDOUT|HALL_TEST),('hall_holdout',FINAL)]:
        print(name)
        s,e=score(model,test,True)
        stats[name]=dict(s)
        for field in ('pact','mirror'):
            stats[name][field+'_precision']=round(s[field+'_correct']/max(1,s[field+'_predicted']),4)
            stats[name][field+'_recall']=round(s[field+'_correct']/max(1,s[field+'_visible']),4)
        if e:raise AssertionError(e[:1])
    stats['negative_controls']=negatives(model)
    if any(x['false_accepted'] for x in stats['negative_controls'].values()):
        raise AssertionError("non-target controls failed")
    stats['masks']=occlusion(model)
    print(stats['masks'])
    return stats

def corrections():
    records=json.loads((V/'runs.json').read_text('utf8'))['runs']
    links=json.loads((V/'review-links.json').read_text('utf8'))
    changes=[]
    for i,key,old,new,proof in [
        (4828,'pact','敌血+15%','敌血+30%','契约第6槽心形图标右下可见 +30%，不是 +15%。MetaUpgradeData.lua:932。'),
        (324,'mirror','满血首击+75%','背刺+50%','镜子第1槽紫色图标，百分比为 +50%，不是绿色首击 +75%。MetaUpgradeData.lua:884。'),
        (2554,'mirror','满血首击+75%','背刺+50%','镜子第1槽紫色图标，百分比为 +50%，不是绿色首击 +75%。MetaUpgradeData.lua:884。')]:
        pos=next(int(k)-1 for k,ids in links.items() if str(i) in ids)
        row=records[pos]
        assert old in row[key] and new in truth(HOLDOUT[i]).values()
        changes.append({'alias':i,'game':1,'time':row['time'],'level':row['level'],'field':key,
            'old':old,'new':new,'before':row[key],'after':row[key].replace(old,new),'reason':proof})
    return changes
if __name__=='__main__':
    stats=verify()
    write('pact-metrics.json',stats)
    write('pact-icons.json',build())
    write('pact-corrections.json',corrections())
