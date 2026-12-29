"""Repair incomplete frame caches without modifying completed lessons."""
import json
import math
import tempfile
import sys
from pathlib import Path
# Standalone checks may run before sampling38 installs the private wheel path.
_decoder = str(Path(__file__).resolve().parent/'decoder')
if Path(_decoder).is_dir() and _decoder not in sys.path:
    sys.path.insert(0,_decoder)
from PIL import Image

class SourceRejected(PermissionError):
    """Explicit video source policy failure, never an OS file error."""


def _number(value):
    return type(value) in (float,int) and math.isfinite(value)


def shape(data,cid,page):
    try:
        if not isinstance(data,dict) or type(data.get('cid')) is not int or data['cid']<=0:
            raise ValueError('invalid source')
        return _shape(data,cid,page)
    except (TypeError,KeyError,OverflowError) as e:
        raise ValueError('invalid coverage') from e

def _shape(data,cid,page):
    if data['cid']!=cid or type(data.get('page')) is not int or data['page']!=page:
        raise ValueError('source changed')
    duration=data['duration']
    groups=data['groups']
    if (type(groups) is not int or groups<1 or not _number(duration) or duration<=0 or
        type(data.get('decoded')) is not int or data['decoded']<groups*6 or
        not _number(data['audioSeconds']) or data['audioSeconds']<=0 or
        not _number(data['videoEnd']) or data['videoEnd']<0 or
        not abs(data['audioSeconds']-duration)<=2 or not abs(data['videoEnd']-duration)<=1.2):
        raise ValueError('incomplete media')
    times=data['times']
    if 'speech' in data:
        speech=data['speech']
        if not isinstance(speech,list):raise ValueError('invalid transcript data')
        # The decoder returns raw segments before the writer stores the count.
        # Absence of both fields does not establish that a video was silent.
        data.setdefault('segments',len(speech))
        if len(speech)!=data['segments']:raise ValueError('invalid transcript count')
        last=-1
        for row in speech:
            if (not isinstance(row,(list,tuple)) or len(row)!=2 or not isinstance(row[1],str)
                    or not row[1].strip() or not _number(row[0]) or not 0<=row[0]<=duration+2
                    or row[0]<last):
                raise ValueError('invalid transcript segment')
            last=row[0]
    if type(data.get('segments')) is not int or data['segments']<0:
        raise ValueError('missing or invalid transcript count')
    if (not isinstance(times,list) or len(times)!=groups*6 or not all(_number(t) and 0<=t<=duration+.01 for t in times)
            or any(x>=y for x,y in zip(times,times[1:]))):
        raise ValueError('invalid timeline')
    return groups

def valid_sheet(pic):
    try:
        with Image.open(pic,formats=['PNG']) as img:
            if img.size!=(960,810):return False
            img.verify()
        with Image.open(pic,formats=['PNG']) as img:img.load()
        return True
    except (OSError,SyntaxError,ValueError,Image.DecompressionBombError):
        return False

def validate_prefetch(data,bv,cid,page):
    groups=shape(data,cid,page)
    if type(data.get('prefetched',False)) is not bool:
        raise ValueError('invalid prefetch flag')
    if 'producer' in data and data['producer']!=bv:
        raise ValueError('wrong prefetch source')
    if data.get('prefetched'):
        if data.get('producer')!=bv or page!=1:
            raise ValueError('wrong prefetch')
        stamp=data.get('preparedAt')
        if type(stamp) not in (int,float) or not 0<stamp<float('inf'):
            raise ValueError('invalid prefetch time')
    return groups

def restore_unstarted(folder,cid,page,guard,rescan,put):
    # With no existing lessons it is safe to regenerate this complete page.
    # Commit coverage last; an interrupted transfer leaves the rejected
    # manifest in place and retrying cannot trust a half-copied page.
    if any(folder.glob('*.lesson')):
        raise ValueError('protect prior lessons')
    guard()
    with tempfile.TemporaryDirectory(dir=folder.parent,prefix='rescan-') as scratch:
        root=Path(scratch)
        fresh=rescan(root)
        groups=shape(fresh,cid,page)
        fresh['segments']=len(fresh['speech'])
        source=root/str(page-1)
        for k in range(groups):
            guard()
            if not valid_sheet(source/f'{k}.png'):raise ValueError('invalid replacement')
        guard()
        if any(folder.glob('*.lesson')):raise ValueError('page now in use')
        for k in range(groups):
            (source/f'{k}.png').replace(folder/f'{k}.png')
        put(folder/'coverage.json',fresh)
        return fresh

def check_lessons(folder,data,groups,guard):
    expected={f'{k}.lesson' for k in range(groups)}
    if any(file.name not in expected for file in folder.glob('*.lesson')):
        raise ValueError('orphaned lesson outside timeline')
    unfinished=[]
    for k in range(groups):
        guard()
        note=folder/f'{k}.lesson'
        if not note.exists():
            unfinished.append(k)
            continue
        old=json.loads(note.read_text('utf8'))
        if not isinstance(old,dict) or old.get('times')!=data['times'][6*k:6*k+6]:
            raise ValueError('lesson timestamp mismatch')
    return unfinished

def check_resume(root,bv,pages,job,guard):
    # Validate every existing page with notes before writing even the first
    # checkpoint. A video may have been reordered or shortened since restart.
    if not isinstance(pages,list) or not pages:
        raise ValueError('empty or invalid page list')
    ids=[p.get('cid') if isinstance(p,dict) else None for p in pages]
    if any(type(cid) is not int or cid<=0 for cid in ids) or len(set(ids))!=len(ids):
        raise ValueError('invalid page identity')
    if max(job.get('pages',0),job.get('page',0))>len(ids):
        raise ValueError('removed page')
    known={str(i) for i in range(len(ids))}
    groups=0
    for folder in root.iterdir():
        guard()
        if not folder.is_dir() or not any(folder.glob('*.lesson')):continue
        if folder.name not in known:raise ValueError('unmatched page with notes')
        i=int(folder.name)
        path=folder/'coverage.json'
        if not path.is_file():raise ValueError('missing coverage for existing lessons')
        data=json.loads(path.read_text('utf8'))
        count=validate_prefetch(data,bv,ids[i],i+1)
        check_lessons(folder,data,count,guard)
        groups+=count
    if groups and groups<job.get('chunks',0) and all(
        any((root/key).glob('*.lesson')) for key in known):
        raise ValueError('checkpoint exceeds available segments')

def ensure_inputs(folder,data,cid,page,guard,rescan,put):
    groups=shape(data,cid,page)
    unfinished=check_lessons(folder,data,groups,guard)
    if not unfinished:return data
    marker=folder/'repair.pending'
    missing_speech='speech' not in data
    if missing_speech and data.get('segments')==0:
        data['speech']=[]
        missing_speech=False
    damaged=[k for k in unfinished if marker.exists() or not valid_sheet(folder/f'{k}.png')]
    if not damaged and not missing_speech:return data
    # Decode the affected part in isolation. A different frame selector may
    # choose different times; only adopt timestamps for restored sheets.
    guard()
    with tempfile.TemporaryDirectory(dir=folder.parent,prefix='repair-') as tmp:
        root=Path(tmp)
        fresh=rescan(root)
        if shape(fresh,cid,page)!=groups or abs(fresh['duration']-data['duration'])>.05:
            raise ValueError('repair source mismatch')
        merged=dict(data,times=data['times'][:])
        if missing_speech:
            merged.update(speech=fresh['speech'],segments=len(fresh['speech']))
        for k in damaged:
            pic=root/str(page-1)/f'{k}.png'
            if not valid_sheet(pic):raise ValueError('repair failed')
            merged['times'][6*k:6*k+6]=fresh['times'][6*k:6*k+6]
        shape(merged,cid,page)
        guard()
        # If interrupted between sheet replacement and the metadata commit,
        # rebuild unfinished sheets on the next attempt before using any.
        marker.write_text('pending','ascii')
        for k in damaged:
            (root/str(page-1)/f'{k}.png').replace(folder/f'{k}.png')
        put(folder/'coverage.json',merged)
        marker.unlink()
        return merged
