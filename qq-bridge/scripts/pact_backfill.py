"""Offline backfill strictly over reviewed source mappings.

Only pact-backfill.json is a bot payload. pact-image-index.LOCAL.json
contains file locations for local review and must never be distributed.
"""
from pact_build import BASE, V, DEST, INI, KEYS, source, read, write, reader
from collections import Counter, defaultdict
import json, re
from unicodedata import normalize

M=BASE/'state/materials'
def load(path):return json.loads(path.read_text('utf8'))
def key(row):return (row['game'],row['level'],row['time'])
def identity(row):return {k:row[k] for k in ('game','time','level','weapon','aspect')}
def links():
    audit=load(M/'hall_audit.json')['links']
    hall=load(M/'hall.json')
    old=load(V/'runs.json')['runs']
    look=load(V/'review-links.json')
    oldCheck=load(V/'vl.json')
    verified={row[0]:row for line in (V/'verified.txt').read_text('utf8').splitlines()
              if line and (row:=line.split('|'))}
    names=load(M/'hall_vl.json')
    mapped=[]
    for pos,row in enumerate(old):
        entry=dict(row)
        ids=[]
        aliases=look[str(pos+1)]
        ref=verified[','.join(aliases)]
        assert key(row)==(int(ref[1]),int(ref[2]) if ref[2] else None,ref[3])
        if row['game']==1:assert ref[4]==row['weapon']
        for name in aliases:
            alias=int(name)
            k=sorted(INI)[alias] if alias<1000 else KEYS[alias-1000]
            f=source(alias)
            assert f.is_file() and oldCheck[k].get('detail')
            ids.append((alias,'vision',pos))
        mapped.append((entry,ids))
    assert len(audit)==len(hall['runs'])+len(hall['enrich'])
    for a in audit:
        idx=a['idx'];field=a['destination'];pos=a['position']
        alias=-1-idx
        row=hall[field][pos]
        path=source(alias)
        label=normalize('NFKC',path.stem).replace('关刀','矛4').translate(str.maketrans('一二三四','1234'))
        assert row['weapon'] in label and str(row['level']) in label
        assert names[str(idx)]
        if a.get('vl_time'):
            assert re.sub(r'\D','',row['time']) in re.sub(r'\D','',names[str(idx)])
        link=(alias,'hall.'+field,pos)
        if field=='enrich':
            hit=[(prior,ids) for prior,ids in mapped if key(prior)==key(row)]
            assert len(hit)==1
            prior,ids=hit[0]
            assert not prior['weapon'] or row['weapon']==prior['weapon']
            for prop in ['pact','mirror','weapon','aspect']:
                if not prior[prop] or (prop=='aspect' and len(prior[prop])<2):
                    prior[prop]=row[prop]
            ids.append(link)
        else:mapped.append((row,[link]))
    return mapped

def run():
    model=load(DEST/'pact-icons.json')
    corrections=load(DEST/'pact-corrections.json')
    records=links()
    index=[]
    for row,aliases in records:
        for i,origin,pos in aliases:
            index.append(dict(identity(row),alias=i,origin=origin,index=pos,path=str(source(i).resolve())))
    write('pact-image-index.LOCAL.json',index)
    print('local index',len(index),flush=True)
    multiplicity=Counter(key(r) for r,_ in records)
    summary=Counter();results=[];local=[]
    for row,aliases in records:
        if row['game']!=1:continue
        summary['game1_rows']+=1
        images=defaultdict(set);bad=set()
        for i,origin,pos in aliases:
            answer=reader.recognize(read(i),model)
            summary['images']+=1;summary['layout_pass']+=bool(answer['layout'])
            for field in ('pact','mirror'):
                if answer[field]:images[field].add(answer[field])
            for k,label in answer['slots'].items():
                for text in (row['pact'],row['mirror']):
                    expected=set(text.split('、'))&set(reader.LABELS[k].values())
                    if expected and label not in expected:bad.update(expected)
        if not row['time'] or row['level'] is None or multiplicity[key(row)]!=1:
            summary['no_unique_reference']+=1
            continue
        summary['mapped']+=1
        entry=dict(identity(row),pact='',mirror='',fixes=[])
        for x in corrections:
            if key(x)!=key(row) or not any(i==x['alias'] for i,_,_ in aliases):continue
            assert row[x['field']]==x['before']
            entry['fixes'].append({q:x[q] for q in ('field','before','after')})
            bad.discard(x['old'])
        if bad:
            local.append(dict(identity(row),aliases=[i for i,*_ in aliases],conflict=sorted(bad)))
            summary['unresolved_conflict']+=1
            continue
        for f in ('pact','mirror'):
            if row[f]:continue
            summary['empty_'+f]+=1
            if len(images[f])!=1:continue
            entry[f]=next(iter(images[f]))
            assert len(entry[f])<=180
            summary['filled_'+f]+=1
        if entry['pact'] or entry['mirror']:summary['filled_rows']+=1
        if entry['fixes']:summary['correction_rows']+=1
        if entry['pact'] or entry['mirror'] or entry['fixes']:results.append(entry)
    assert summary['correction_rows']==len(corrections)
    assert len(results)==len(set(map(key,results)))
    summary['payload_rows']=len(results)
    write('pact-backfill.json',results)
    write('pact-backfill-audit.json',dict(totals=summary,uncertain=local))
    print(dict(summary),flush=True)
if __name__=='__main__':run()
