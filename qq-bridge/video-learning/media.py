import re,requests,json,time,sys,subprocess,urllib.parse as url,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent
UID=95452931
IDS='BV1j6av6yE2L BV1GFKo6wELQ BV1PtKHzKE6R BV16LK3zYEzc BV1T6c3euEKr BV1KCykYSE5s BV16ZtxeTEJs'.split()
def fetch(uri):
    if uri.startswith('//'):uri='https:'+uri
    u=url.urlsplit(uri)
    if u.scheme!='https' or not (u.hostname=='api.bilibili.com' or u.hostname.endswith('.hdslb.com') or u.hostname.endswith('.bilibili.com')):raise ValueError('host')
    with requests.get(uri,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.bilibili.com/'},timeout=12,allow_redirects=False,stream=True) as r:
        if r.status_code!=200:raise ValueError(str(r.status_code))
        b=bytearray()
        for c in r.iter_content(65536):
            b.extend(c)
            if len(b)>16000000:raise ValueError('large')
        return bytes(b)
def api(path):
    r=json.loads(fetch('https://api.bilibili.com/x/'+path))
    if r['code']:raise ValueError(str(r['code']))
    return r['data']
def one(bv):
    d=api('web-interface/view?bvid='+bv)
    if d['owner']['mid']!=UID or d['bvid']!=bv or not re.search('哈迪斯|HADES|黑帝斯',d['title'],re.I) or '转载' in d['title'] or d.get('is_upower_exclusive'):raise PermissionError('outside scope')
    info=dict(mid=UID,bv=bv,title=d['title'],desc=d['desc'][:2400],date=d['pubdate'],pages=len(d['pages']),duration=d['pages'][0]['duration'])
    sub=[]
    for s in d.get('subtitle',{}).get('list',[]):
        if s.get('lan','').startswith('zh') and s.get('subtitle_url'):
            sub=json.loads(fetch(s['subtitle_url']))['body'];break
    info['subtitles']=' '.join(str(round(s['from']))+'秒'+s['content'] for s in sub)[:1800]

    a=api('player/videoshot?index=1&bvid='+bv+'&cid='+str(d['pages'][0]['cid']))
    count=a['img_x_len']*a['img_y_len'];n=min(len(a['index'])-1,count*len(a['image']))
    if n<6:raise ValueError('short')
    ids=sorted(set(int((n-1)*p) for p in [.07,.22,.39,.54,.73,.90]))
    images={}
    for i in ids:
        k=i//count
        if k not in images:images[k]=base64.b64encode(fetch(a['image'][k])).decode()
    times=[a['index'][i+1] for i in ids]
    spec=dict(cols=a['img_x_len'],rows=a['img_y_len'],ids=ids,images=images)
    p=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'frames.ps1')],input=json.dumps(spec).encode(),capture_output=True,timeout=40)
    if p.returncode:raise ValueError('decoder '+p.stderr.decode(errors='ignore')[:100])
    info.update(times=times,frame=p.stdout.decode().strip())
    return info
