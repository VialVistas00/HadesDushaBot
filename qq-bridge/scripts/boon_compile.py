"""Build the Hades I feature bank. The sequel has its own compiler."""
from boon_model import *

def get(f):
    with Image.open(f) as im:
        return np.array(im.convert('RGB'))

def create():
    from boon_fit import pin_fit
    meta=build1(1)
    meta['headers']=[np.round(bi._header(get(paths[i]),1,[(0,0)])[0]*250).astype(int).tolist()
                     for i in (6,8,29,4)]
    pin_fit(meta)
    result={'version':1,'1':meta}
    (OUT.parent/'boon-icons.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
    return result

if __name__=='__main__':
    model=create()['1']
    print('labels',len(model['labels']),'blocked',len(model['blocked']))
