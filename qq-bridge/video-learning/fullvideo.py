from sampling38 import Timeline
from concurrent.futures import ThreadPoolExecutor
import threading,time,sys,os,io,json,base64,tempfile,shutil,re,math
from pathlib import Path
from repair38 import SourceRejected
from urllib.parse import urlsplit
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'decoder'))
import av,numpy as np,sherpa_onnx as so,requests
from PIL import Image
from media import api,UID
MODEL=D/'sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09'
def recognizer(threads=4):
 return so.OfflineRecognizer.from_sense_voice(model=str(MODEL/'model.int8.onnx'),tokens=str(MODEL/'tokens.txt'),language='zh',use_itn=True,num_threads=threads)
def noop():pass

def polling(guard):
 # Avoid parsing QQ status JSON on every frame.
 due=0
 def poll():
  nonlocal due
  now=time.monotonic()
  if now>=due:
   guard()
   due=now+.25
 return poll

def speech(path,asr,guard=noop):
 guard()
 poll=polling(guard)
 c=so.VadModelConfig()
 c.silero_vad.model=str(D/'silero_vad_v5.onnx')
 c.silero_vad.threshold=.62;c.silero_vad.min_speech_duration=.45;c.silero_vad.max_speech_duration=18
 c.sample_rate=16000
 vad=so.VoiceActivityDetector(c,buffer_size_in_seconds=45)
 total=0;lines=[];left=np.empty(0,np.float32)
 def emit():
  while not vad.empty():
   guard()
   seg=vad.front
   stream=asr.create_stream()
   stream.accept_waveform(16000,seg.samples)
   asr.decode_stream(stream)
   text=re.sub(r'<\|.*?\|>','',stream.result.text).strip()
   if len(text)>=3 and re.search('[一-龥]',text) and not re.search(r'(.)\1{4}|(喊|啊|嗯){3}|https|[0-9]{6}',text):
    lines.append([round(seg.start/16000,2),text[:250]])
   vad.pop()
 with av.open(str(path)) as f:
  res=av.AudioResampler(format='flt',layout='mono',rate=16000)
  for frame in f.decode(audio=0):
   poll()
   for part in res.resample(frame):
    arr=part.to_ndarray().reshape(-1);total+=len(arr)
    a=np.concatenate((left,arr));end=len(a)//512*512
    for i in range(0,end,512):vad.accept_waveform(a[i:i+512])
    left=a[end:];emit()
  for part in res.resample(None):
   arr=part.to_ndarray().reshape(-1);total+=len(arr);left=np.concatenate((left,arr))
  for i in range(0,len(left),512):vad.accept_waveform(np.pad(left[i:i+512],(0,max(0,512-len(left[i:i+512])))))
  guard();vad.flush();emit()
 return round(total/16000,3),lines
class StreamFailure(ValueError):
 """Only transport and media-response failures may select another URL."""

def chunks(response):
 try:
  yield from response.iter_content(262144)
 except requests.RequestException as error:
  raise StreamFailure('stream read failed') from error

def check_container(path,guard):
 # DASH MP4: skip payloads by size rather than reading the video again.
 # Frame and duration checks in scan still decide actual completeness.
 with path.open('rb') as src:
  total=os.fstat(src.fileno()).st_size
  offset=0
  metadata=media=False
  poll=polling(guard)
  while offset<total:
   poll()
   src.seek(offset)
   header=src.read(8)
   if len(header)!=8:raise StreamFailure('short box header')
   if offset==0 and header.startswith(b'\x1aE\xdf\xa3'):
    return  # WebM uses EBML; leave its validation to the decoder.
   size=int.from_bytes(header[:4],'big')
   kind=header[4:]
   minimum=8
   if size==1:
    extended=src.read(8)
    if len(extended)!=8:raise StreamFailure('short extended header')
    size=int.from_bytes(extended,'big')
    minimum=16
   elif size==0:size=total-offset
   if size<minimum or size>total-offset:raise StreamFailure('invalid box size')
   if kind==b'moov' and size>minimum:metadata=True
   if kind==b'mdat' and size>minimum:media=True
   offset+=size
  if not metadata or not media:raise StreamFailure('missing media or metadata')

def media_url(uri):
 if not isinstance(uri,str) or not uri or any(c.isspace() for c in uri):return False
 try:
  u=urlsplit(uri)
  return (u.scheme=='https' and u.username is None and u.port in (None,443)
          and (u.hostname or '').endswith(('.bilivideo.com','.bilivideo.cn','.hdslb.com')))
 except ValueError:return False

def stream_urls(kind,streams):
 # Keep a representation's mirrors together. Only usable, distinct URLs
 # consume the retry budget. Do not rewrite the signed query string.
 ranked=[]
 for row in streams or []:
  if not isinstance(row,dict):continue
  rate=row.get('bandwidth')
  if type(rate) is not int or rate<=0:continue
  rank=(rate,)
  if kind=='video':
   height=row.get('height')
   if type(height) is not int or height<=0:continue
   rank=(abs(height-720),not str(row.get('codecs','')).lower().startswith('avc'),rate)
  ranked.append((rank,row))
 urls=[]
 for _,row in sorted(ranked,key=lambda pair:pair[0]):
  backups=row.get('backupUrl') or row.get('backup_url') or []
  if isinstance(backups,str):backups=[backups]
  if not isinstance(backups,list):backups=[]
  for uri in [row.get('baseUrl'),row.get('base_url'),*backups]:
   if not media_url(uri) or uri in urls:continue
   urls.append(uri)
   if len(urls)==12:return urls
 if not urls:raise StreamFailure('no usable '+kind+' stream')
 return urls

def download(stream,path,remaining=3,guard=noop,throttle=None):
 guard()
 uri=stream['baseUrl']
 if not media_url(uri):raise StreamFailure('cdn')
 try:
  response=requests.get(uri,stream=True,timeout=(5,30),headers={'Referer':'https://www.bilibili.com/','User-Agent':'Mozilla/5.0','Range':'bytes=0-'},allow_redirects=False)
 except requests.RequestException as error:
  raise StreamFailure('stream connection failed') from error
 with response as r:
  if r.is_redirect and remaining:
   from urllib.parse import urljoin
   try:target=urljoin(uri,r.headers['Location'])
   except (KeyError,ValueError) as error:raise StreamFailure('redirect') from error
   return download({'baseUrl':target},path,remaining-1,guard,throttle)
  if r.status_code not in (200,206):raise StreamFailure('stream unavailable '+str(r.status_code))
  mime=r.headers.get('Content-Type','').partition(';')[0].strip().lower()
  if mime in ('text/html','application/json','application/xml','text/xml') or mime.endswith(('+json','+xml')):
   raise StreamFailure('non-media response')
  length=r.headers.get('Content-Length')
  if length is not None and not re.fullmatch('[0-9]{1,18}',length):raise StreamFailure('length')
  expected=int(length) if length is not None else None
  if r.status_code==206:
   match=re.fullmatch('bytes 0-([0-9]{1,18})/([0-9]{1,18})',r.headers.get('Content-Range',''))
   if not match:raise StreamFailure('range')
   end,total=map(int,match.groups())
   if end+1!=total or expected not in (None,total):raise StreamFailure('short range')
   expected=total
  with path.open('wb') as f:
   for chunk in chunks(r):
    guard()
    if throttle:throttle(len(chunk))
    if f.tell()+len(chunk)>3000000000 or shutil.disk_usage(D).free<4000000000:raise OSError('space')
    f.write(chunk)
   if not f.tell() or expected not in (None,f.tell()):raise StreamFailure('incomplete')
 check_container(path,guard)

def check_track(path,kind,seconds):
 # Inspect stream metadata only. A complete MP4 box can still be the
 # last surviving fragment of a much longer upload.
 try:
  with av.open(str(path)) as container:
   tracks=getattr(container.streams,kind)
   if not tracks:raise StreamFailure('missing '+kind+' track')
   track=tracks[0]
   if track.duration is None or track.time_base is None:return
   duration=float(track.duration*track.time_base)
   if duration>0 and abs(duration-seconds)>(2 if kind=='audio' else 1.2):
    raise StreamFailure(kind+' duration mismatch')
 except (av.error.InvalidDataError,av.error.EOFError) as error:
  raise StreamFailure('invalid '+kind+' track') from error

def scan(bv,page,out,asr,guard=noop,*,video_threads=5,throttle=None,cancelled=None):
 guard()
 d=api('web-interface/view?bvid='+bv)
 if d['bvid']!=bv or d['owner']['mid']!=UID or not re.search('哈迪斯|hades|黑帝斯',d['title'],re.I) or re.search('转载|搬运|代发',d['title']) or d.get('is_upower_exclusive'):raise SourceRejected()
 guard()
 p=d['pages'][page]
 play=api('player/playurl?bvid='+bv+'&cid='+str(p['cid'])+'&qn=64&fnval=16')
 dash=play['dash'];seconds=play['timelength']/1000
 if abs(seconds-p['duration'])>max(3,p['duration']*.01):raise ValueError('preview')
 video=stream_urls('video',dash.get('video'))
 audio=stream_urls('audio',dash.get('audio'))
 dest=out/str(page);dest.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory(dir=dest) as folder:
  v=Path(folder)/'v.mp4';a=Path(folder)/'a.mp4'
  stage=Path(folder)
  if cancelled is None:cancelled=threading.Event()
  failure_lock=threading.Lock()
  failures=[]
  def fail(error):
   # Record the cause before waking a sibling blocked on resource limits.
   with failure_lock:
    if not failures:failures.append(error)
    cancelled.set()
    return failures[0]
  def audio_guard():
   if cancelled.is_set():raise InterruptedError()
   guard()
  def retrieve(kind,urls,path,check,decode):
   for addr in urls:
    check()
    try:
     download({'baseUrl':addr},path,guard=check,throttle=throttle)
     check()
     check_track(path,kind,seconds)
     check()
     return decode()
    except StreamFailure as error:last_error=error
    except (av.error.InvalidDataError,av.error.EOFError) as error:last_error=error
   if isinstance(last_error,StreamFailure):raise last_error
   raise StreamFailure('no decodable '+kind+' stream') from last_error
  def decode_audio():
   length,trans=speech(a,asr,audio_guard)
   if not math.isfinite(length) or length<=0 or abs(length-seconds)>2:
    raise StreamFailure('truncated audio')
   return length,trans
  def sound():
   try:
    return retrieve('audio',audio,a,audio_guard,decode_audio)
   except Exception as error:
    fail(error)
    raise
  with ThreadPoolExecutor(max_workers=1) as pool:
   audioResult=pool.submit(sound)
   def video_guard():
    if audioResult.done():audioResult.result()
    guard()
   groups=max(1,math.ceil(seconds/90))
   def decode_video():
    # An attempt owns its sampling state and sheets until fully validated.
    with tempfile.TemporaryDirectory(dir=stage) as attempt:
     scratch=Path(attempt)
     timeline=Timeline(seconds,groups)
     count=0;last=0
     poll=polling(video_guard)
     with av.open(str(v)) as f:
      f.streams.video[0].codec_context.thread_count=video_threads
      for frame in f.decode(video=0):
       poll()
       count+=1;last=frame.time
       if last is None or not math.isfinite(last):raise StreamFailure('invalid frame timestamp')
       timeline.consider(frame,last,scratch)
     video_guard()
     timeline.flush(scratch)
     times=timeline.times
     if abs(last-seconds)>1.2 or len(times)!=groups*6 or count<len(times):
      raise StreamFailure('truncated video')
     if any(not math.isfinite(t) or not 0<=t<=seconds+.01 for t in times) or any(x>=y for x,y in zip(times,times[1:])):
      raise StreamFailure('invalid video timeline')
     images=[scratch/f'{i}.png' for i in range(groups)]
     if not all(pic.is_file() and pic.stat().st_size for pic in images):
      raise StreamFailure('missing frame sheet')
     for pic in images:pic.replace(stage/pic.name)
     return count,last,times
   try:
    count,last,times=retrieve('video',video,v,video_guard,decode_video)
    length,trans=audioResult.result()
   except Exception as error:
    original=fail(error)
    if original is error:raise
    raise original from None
   finally:
    if not audioResult.done():cancelled.set()
  sheets=[stage/f'{i}.png' for i in range(groups)]
  guard()
  for pic in sheets:pic.replace(dest/pic.name)
 return dict(page=page+1,cid=p['cid'],duration=seconds,videoEnd=last,audioSeconds=length,decoded=count,times=times,speech=trans,groups=groups)
if __name__=='__main__':
 asr=recognizer()
 print('ASR test',speech(MODEL/'test_wavs/zh.wav',asr),flush=True)
 dest=D/'proof';dest.mkdir(exist_ok=True)
 result=scan('BV1T6c3euEKr',0,dest,asr)
 print(result,flush=True)
 (dest/'result.json').write_text(json.dumps(result),'utf8')
