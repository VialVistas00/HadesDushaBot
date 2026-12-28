from worker import read,save
import collections,hashlib
a=read('status.json')
v=read('verified35.json')
r=read('v39/published.json')
a.update(version='3.9',cards=len(v)+len(read('linked35.json')),strategies=r['profiles'],reviewedSegments=r['segments'])
save('status.json',a)
print(a)
print(collections.Counter(x['kind'] for x in v.values()))
print('matched',sum(1 for x in r['review'].values() if 'corroborates' in x))
print('unmodified',read('v39/before/progress.json')==read('progress.json'))
print('6Q',len(list(__import__('pathlib').Path('v39').glob('*.six'))))
