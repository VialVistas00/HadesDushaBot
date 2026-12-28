from sampling38 import Timeline
from concurrent.futures import ThreadPoolExecutor
import sys,os,io,json,base64,tempfile,shutil,re,math
from pathlib import Path
from urllib.parse import urlsplit
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'decoder'))
import av,numpy as np,sherpa_onnx as so,requests
from PIL import Image
from media import api,UID
MODEL=D/'sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09'
def recognizer():
 return so.OfflineRecognizer.from_sense_voice(model=str(MODEL/'model.int8.onnx'),tokens=str(MODEL/'tokens.txt'),language='zh',use_itn=True,num_threads=4)
def speech(path,asr):
 c=so.VadModelConfig()
 c.silero_vad.model=str(D/'silero_vad_v5.onnx')
 c.silero_vad.threshold=.62;c.silero_vad.min_speech_duration=.45;c.silero_vad.max_speech_duration=18
 c.sample_rate=16000
 vad=so.VoiceActivityDetector(c,buffer_size_in_seconds=45)
 total=0;lines=[];left=np.empty(0,np.float32)
 def emit():
  while not vad.empty():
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
   for part in res.resample(frame):
    arr=part.to_ndarray().reshape(-1);total+=len(arr)
    a=np.concatenate((left,arr));end=len(a)//512*512
    for i in range(0,end,512):vad.accept_waveform(a[i:i+512])
    left=a[end:];emit()
  for part in res.resample(None):
   arr=part.to_ndarray().reshape(-1);total+=len(arr);left=np.concatenate((left,arr))
  for i in range(0,len(left),512):vad.accept_waveform(np.pad(left[i:i+512],(0,max(0,512-len(left[i:i+512])))))
  vad.flush();emit()
 return round(total/16000,3),lines
def download(stream,path,remaining=3):
 uri=stream['baseUrl'];u=urlsplit(uri)
 if u.scheme!='https' or not u.hostname.endswith(('.bilivideo.com','.bilivideo.cn','.hdslb.com')):raise ValueError('cdn')
 with requests.get(uri,stream=True,timeout=(5,30),headers={'Referer':'https://www.bilibili.com/','User-Agent':'Mozilla/5.0','Range':'bytes=0-'},allow_redirects=False) as r:
  if r.is_redirect and remaining:
   from urllib.parse import urljoin
   return download({'baseUrl':urljoin(uri,r.headers['Location'])},path,remaining-1)
  if r.status_code==206 and not r.headers.get('Content-Range','').startswith('bytes 0-'):raise ValueError('range')
  if r.status_code not in [200,206]:raise ValueError('stream unavailable '+str(r.status_code))
  with path.open('wb') as f:
   for chunk in r.iter_content(262144):
    if f.tell()>3000000000 or shutil.disk_usage(D).free<4000000000:raise OSError('space')
    f.write(chunk)
  if r.status_code==206 and path.stat().st_size!=int(r.headers['Content-Range'].split('/')[-1]):raise ValueError('short range')
  if r.headers.get('Content-Length') and path.stat().st_size!=int(r.headers['Content-Length']):raise ValueError('incomplete')
def scan(bv,page,out,asr):
 d=api('web-interface/view?bvid='+bv)
 if d['bvid']!=bv or d['owner']['mid']!=UID or not re.search('哈迪斯|hades|黑帝斯',d['title'],re.I) or re.search('转载|搬运|代发',d['title']) or d.get('is_upower_exclusive'):raise PermissionError()
 p=d['pages'][page]
 play=api('player/playurl?bvid='+bv+'&cid='+str(p['cid'])+'&qn=64&fnval=16')
 dash=play['dash'];seconds=play['timelength']/1000
 if abs(seconds-p['duration'])>max(3,p['duration']*.01):raise ValueError('preview')
 video=min(dash['video'],key=lambda v:(abs(v['height']-720),not v['codecs'].startswith('avc'),v['bandwidth']))
 audio=min(dash['audio'],key=lambda v:v['bandwidth'])
 dest=out/str(page);dest.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory(dir=dest) as folder:
  v=Path(folder)/'v.mp4';a=Path(folder)/'a.mp4'
  def retrieve(kind,preferred,path):
   choices=[preferred]+[q for q in dash[kind] if q!=preferred]
   urls=list(dict.fromkeys([q['baseUrl'] for q in choices]+[u for q in choices for u in (q.get('backupUrl') or [])]))
   for addr in urls[:12]:
    try:download({'baseUrl':addr},path);break
    except (requests.RequestException,ValueError):continue
   else:raise ValueError('no complete official '+kind+' stream')
  def sound():
   retrieve('audio',audio,a)
   return speech(a,asr)
  with ThreadPoolExecutor(max_workers=1) as pool:
   audioResult=pool.submit(sound)
   retrieve('video',video,v)
   groups=max(1,math.ceil(seconds/90));timeline=Timeline(seconds,groups);count=0;last=0
   with av.open(str(v)) as f:
    f.streams.video[0].codec_context.thread_count=5
    for frame in f.decode(video=0):
     count+=1;last=frame.time
     timeline.consider(frame,last,dest)
   timeline.flush(dest);times=timeline.times
   length,trans=audioResult.result()
  if abs(last-seconds)>1.2 or abs(length-seconds)>2 or len(times)!=groups*6:raise ValueError('truncated')
 return dict(page=page+1,cid=p['cid'],duration=seconds,videoEnd=last,audioSeconds=length,decoded=count,times=times,speech=trans,groups=groups)
if __name__=='__main__':
 asr=recognizer()
 print('ASR test',speech(MODEL/'test_wavs/zh.wav',asr),flush=True)
 dest=D/'proof';dest.mkdir(exist_ok=True)
 result=scan('BV1T6c3euEKr',0,dest,asr)
 print(result,flush=True)
 (dest/'result.json').write_text(json.dumps(result),'utf8')
