"""Local training and evaluation of anonymous Hades I HUD descriptors.

ids >=0 are entries in the existing V2.5 review. For negative IDs, -n
denotes the n-th hall image, 1-based in sorted order. See hall_util.py.
No player data, images, paths or scores are part of exported templates.
"""
from pathlib import Path
import sys, json, hashlib, time
from collections import defaultdict, Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import pact_icons as reader
from PIL import Image
import numpy as np

BASE=Path(__file__).resolve().parents[1]
V=BASE/'state/vision'
DEST=BASE/'state/revision'
INI=json.loads((V/'initial.json').read_text('utf8'))
KEYS=sorted(set(INI)|set(json.loads((V/'fetch-results.json').read_text('utf8'))))
HALL=sorted((BASE.parent/'资料/热度名人堂').glob('*'))
def source(i):
    if i<0:return HALL[-i-1]
    k=sorted(INI)[i] if i<1000 else KEYS[i-1000]
    f=V/'retrieved'/(k+'.img')
    return f if f.exists() else Path(INI[k][-1])
def read(i):
    with Image.open(source(i)) as im:return np.array(im.convert('RGB'))
def write(name,data):
    (DEST/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),'utf8')

# Independently read all supported slots in fixed order, not the total.
# 0 is blank except the dark mirror-lock symbol. x is excluded from scoring.
# Legend: LABELS in pact_icons.py. Training includes low-level and off states.
TRAIN={
    25:'4222221 2111110000',
    61:'4221221 1011111110',
    75:'4220201 2111112111',
    82:'4222221 1012110000',
    181:'4222221 1121110000',
    260:'4224221 0000000000',
    263:'4220201 1111111111',
    266:'4120001 1211121112',
    1237:'1100000 2111222223',
    1315:'4120001 1211111112',
    2778:'1000000 1222111113',
    3072:'3120202 1111112111',
    4456:'4222211 1011110000',
    -4:'4123211 1210000000',
    -8:'3113222 1110000000',
    -12:'4120201 1111121121',
    -21:'3122021 1112120000',
    -28:'4220101 1111121111',
    -47:'4120201 1111111111',
    -50:'4120201 1111121111',
    -58:'4020211 1111121111',
    -73:'4120201 1111121111',
    -204:'4120211 1111111121',
}
HOLDOUT={
   138:'4222201 1011110000',
   216:'4220201 2111112111',
   324:'4120201 1111112111',
   1003:'4220201 2121111111',
   1136:'4220201 2112112111',
   1416:'4220201 2121111111',
   1634:'4224221 0000000000',
   1719:'4224221 0000000000',
   1742:'4222221 1111110000',
   1786:'4220201 2112112111',
   1976:'4223221 1110000000',
   2099:'4222221 2112110000',
   2149:'4222221 1111110000',
   2329:'4222221 1111110000',
   2554:'4220201 1111112111',
   2590:'4220201 1121111111',
   2999:'4220201 2112112111',
   3777:'4222221 1011110000',
   4348:'4200200 112111112x',
   4431:'4220201 1111111111',
   4444:'4224221 0000000000',
   4599:'4120001 1211121112',
   4787:'4224221 0000000000',
   1524:'4222221 1111110000',
   1848:'4120201 1111111111',
   2416:'4222221 1111110000',
   3508:'4220201 1111111111',
   3548:'4224221 0000000000',
   4905:'4222221 1111110000',
   3183:'4120002 1121111111',
   3087:'4200202 1211111111',
   4828:'4220201 1111111111',
   1487:'4220201 1111111111',
   337:'4100002 1211121111',
   2082:'4210202 1121111111',
   2634:'4210202 1121111121',
   3982:'4210102 1121111121',
   254:'4210202 1121111111',
   3497:'4210202 1121111111',
   4273:'4223021 2110000000',
   3453:'4220201 1111111111',
   3872:'4220201 1111111111',
}
HALL_TEST={
 -1:'4120111 2112111121',
 -7:'3204212 0000000000',
 -9:'4120201 1111121111',
 -11:'4120201 1111121111',
 -20:'4224200 0000000000',
 -26:'4120011 1111111111',
 -27:'4120011 1111111111',
 -32:'4120211 1111121111',
 -42:'4220212 1111121111',
 -75:'4120201 1111121111',
 -100:'4120201 1111111111',
 -114:'4120201 1111121111',
 -180:'4123212 2210000000',
 -208:'4220111 1211111111',
 -261:'4224221 0000000000',
 -288:'3220112 1211111121',
}
def truth(code):
    tags=code.replace(' ','')
    assert len(tags)==len(reader.SLOTS)
    return {k:reader.LABELS[k].get(tag) for k,tag in zip(reader.SLOTS,tags) if tag!='x'}

def build():
    headings=[];slots=defaultdict(lambda:defaultdict(list))
    for image_id,code in TRAIN.items():
        rgb=read(image_id)
        headings.append([a.tolist() for a in reader._heading(rgb)])
        z=reader._region(rgb,(183,29,1227,134))
        for (k,box),tag in zip(reader.SLOTS.items(),code.replace(' ',''),strict=True):
            if tag=='x':continue
            sym,num=reader._slot(z,box)
            variant=1 if image_id in {-28,-50,-204,1315} else 2 if image_id in {-47,-73} else 0
            slots[k][tag].append((variant,(sym,num)))
    # Median of class-specific descriptors avoids carrying image samples.
    def centre(arrays):
        return [np.median(part,axis=0).astype(float).round(3).tolist() for part in zip(*arrays)]
    def variants(a):
        return [centre([f for v,f in a if v==n]) for n in sorted({v for v,_ in a})]
    return dict(schema=reader.VERSION,headings=[centre([h for i,h in zip(TRAIN,headings) if i in keys]) for keys in
            [{25,61,82,181,260,263,2778}, {-4,-8,-12,-21,-58,75,266,3072,4456}, {-47,-73}, {-28,-50,1315,-204}]],
        slots={k:{tag:variants(arr) for tag,arr in classes.items()} for k,classes in slots.items()})

def score(model,d,debug=False):
    result=Counter();errors=[]
    for i,code in d.items():
        rgb=read(i)
        answer=reader.recognize(rgb,model)
        ans=answer['slots'];gold=truth(code)
        result['frames']+=1
        result['accepted']+=bool(ans)
        if not ans and debug:print('reject',i)
        bad=[(k,v,gold[k]) for k,v in ans.items() if k in gold and v!=gold[k]]
        for k,v in gold.items():
            cat='pact' if k in reader.P else 'mirror'
            result[cat+'_visible']+=bool(v)
            result[cat+'_predicted']+=bool(ans.get(k))
            result[cat+'_correct']+=bool(v and ans.get(k)==v)
        if bad:errors.append((i,bad))
    print(dict(result),'errors',errors[:15])
    return result,errors

if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    model=build()
    for name,p in [('fit',TRAIN),('independent',HOLDOUT),('hall',HALL_TEST)]:
        print(name)
        score(model,p,True)
    print('size',len(json.dumps(model)))
