"""Offline foreground scanner interruption tests."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Box
from unittest.mock import patch
import numpy as np

SRC=Path(__file__).resolve().parents[1]/'state/v38/fullvideo38.py'
BV='BV0000000001'

def box(kind,payload):
    return (8+len(payload)).to_bytes(4,'big')+kind+payload

INIT=box(b'ftyp',b'isom0000')+box(b'moov',b'init')
MEDIA=INIT+box(b'mdat',b'data')

class Decode(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.page=self.root/'0'
        self.page.mkdir()
        self.pic=self.page/'0.png'
        self.pic.write_bytes(b'original')
        self.meta=Box(bvid=BV,title='Hades',owner=dict(mid=42),pages=[dict(cid=1,duration=6)])
        stream=dict(baseUrl='https://test.bilivideo.com/media',height=720,codecs='avc',bandwidth=1)
        play=dict(timelength=6000,dash=dict(video=[stream],audio=[stream]))
        api=lambda q:vars(self.meta) if q.startswith('web-') else play
        self.frames=0
        self.closed=False
        self.stop=False
        owner=self
        class Video:
            streams=Box(video=[Box(codec_context=Box(),duration=6,time_base=1)],audio=[Box(duration=6,time_base=1)])
            def __enter__(self):return self
            def __exit__(self,*exc):owner.closed=True
            def decode(self,**kw):
                for i in range(6):
                    owner.frames+=1
                    yield Box(time=i+1)
        class Timeline:
            def __init__(self,*args):self.times=[]
            def consider(self,frame,t,folder):
                (folder/'0.png').write_bytes(b'new')
                self.times.append(t)
                if owner.frames==2:owner.stop=True
            def flush(self,folder):pass
        spec=importlib.util.spec_from_file_location('scanner',SRC)
        m=self.m=importlib.util.module_from_spec(spec)
        with patch.object(sys,'path',[str(SRC.parent),*sys.path]),patch.dict(sys.modules,
                media=Box(api=api,UID=42),sampling38=Box(Timeline=Timeline),av=Box(open=lambda _:Video(),error=Box(InvalidDataError=SyntaxError,EOFError=EOFError)),
                sherpa_onnx=Box(),requests=Box(RequestException=RuntimeError)):
            spec.loader.exec_module(m)
        m.time=Box(monotonic=lambda:self.frames)

    def guard(self):
        if self.stop:raise InterruptedError()

    def test_cancel_and_resume(self):
        m=self.m
        m.download=lambda *a,**kw:None
        m.speech=lambda *a,**kw:(6,[])
        with self.assertRaises(InterruptedError):m.scan(BV,0,self.root,None,self.guard)
        self.assertTrue(self.closed)
        self.assertLess(self.frames,6)
        self.assertEqual(list(self.page.iterdir()),[self.pic])
        self.assertEqual(self.pic.read_bytes(),b'original')
        self.stop=False
        result=m.scan(BV,0,self.root,None)
        self.assertEqual(result['decoded'],6)
        self.assertEqual(self.pic.read_bytes(),b'new')

    def test_speech_stops_before_next_utterance(self):
        m=self.m
        vad=Box(empty=lambda:False,front=Box(start=0,samples=[]),pop=lambda:None,accept_waveform=lambda _:None)
        m.so=Box(VadModelConfig=lambda:Box(silero_vad=Box()),VoiceActivityDetector=lambda *a,**k:vad)
        part=Box(to_ndarray=lambda:np.zeros(512))
        m.av.AudioResampler=lambda **k:Box(resample=lambda _: [part])
        calls=[]
        def decode(stream):
            calls.append(1)
            self.stop=True
            if len(calls)>1:self.fail('extra ASR call')
        asr=Box(create_stream=lambda:Box(accept_waveform=lambda *a:None,result=Box(text='测试语音')),decode_stream=decode)
        with self.assertRaises(InterruptedError):m.speech('fake',asr,self.guard)
        self.assertTrue(self.closed)
        self.assertEqual(len(calls),1)

    def test_truncated_audio_does_not_replace_previous_sheet(self):
        self.m.download=lambda *a,**kw:None
        self.m.speech=lambda *a,**kw:(1,[])
        with self.assertRaisesRegex(ValueError,'truncated'):self.m.scan(BV,0,self.root,None)
        self.assertEqual(self.pic.read_bytes(),b'original')
        self.assertEqual(list(self.page.iterdir()),[self.pic])

    def test_video_failure_cancels_parallel_speech(self):
        import threading
        started=threading.Event()
        failed=threading.Event()
        finished=threading.Event()
        def download(stream,path,**kw):
            if path.name=='v.mp4':
                if not started.wait(2):raise TimeoutError()
                failed.set()
                raise OSError('video failure')
        def speech(path,asr,guard):
            started.set()
            if not failed.wait(2):raise TimeoutError()
            try:
                for _ in range(100):
                    guard()
                    finished.wait(.01)
            except InterruptedError:
                finished.set()
                raise
        self.m.download=download
        self.m.speech=speech
        with self.assertRaisesRegex(OSError,'video failure'):self.m.scan(BV,0,self.root,None)
        self.assertTrue(finished.is_set())
        self.assertEqual(list(self.page.iterdir()),[self.pic])

    def test_stream_closes_when_cancelled_between_chunks(self):
        owner=self
        class Response:
            status_code=200
            is_redirect=False
            headers={}
            def __enter__(self):return self
            def __exit__(self,*args):owner.closed=True
            def iter_content(self,size):
                yield b'first'
                owner.stop=True
                yield b'second'
        self.m.requests.get=lambda *args,**kw:Response()
        target=self.root/'partial'
        with patch.object(self.m.shutil,'disk_usage',return_value=Box(free=10**10)):
            with self.assertRaises(InterruptedError):
                self.m.download(dict(baseUrl='https://test.bilivideo.com/media'),target,guard=self.guard)
        self.assertTrue(self.closed)
        self.assertEqual(target.read_bytes(),b'first')
    def test_prefetch_adapter_throttles_and_cancels_parallel_work(self):
        spec=importlib.util.spec_from_file_location('prefetch_adapter',SRC.with_name('prefetchdecode38.py'))
        adapter=importlib.util.module_from_spec(spec)
        m=self.m
        with patch.dict(sys.modules,fullvideo=m):
            spec.loader.exec_module(adapter)
        with self.assertRaises(RuntimeError):adapter.recognizer()
        m.so.OfflineRecognizer=Box(from_sense_voice=lambda **k:k['num_threads'])
        sizes=[]
        def gate(size=0):
            if size:sizes.append(size)
            self.guard()
        adapter.gate=gate
        self.assertEqual(adapter.recognizer(),2)
        class Response:
            status_code=200
            is_redirect=False
            headers={}
            def __enter__(self):return self
            def __exit__(self,*exc):pass
            def iter_content(self,size):yield MEDIA
        m.requests.get=lambda *a,**kw:Response()
        m.speech=lambda path,asr,guard:(6,[])
        ctx=m.av.open('fake').streams.video[0].codec_context
        with patch.object(m.shutil,'disk_usage',return_value=Box(free=10**10)):
            with self.assertRaises(InterruptedError):adapter.scan(BV,0,self.root,None)
        self.assertEqual(ctx.thread_count,3)
        self.assertIn(len(MEDIA),sizes)
        self.assertEqual(self.pic.read_bytes(),b'original')
        self.assertTrue(self.closed)
    def test_failure_wakes_peer_waiting_in_prefetch_gate(self):
        import threading
        for stalled in ('a.mp4','v.mp4'):
            with self.subTest(stalled=stalled):
                spec=importlib.util.spec_from_file_location('adapter',SRC.with_name('prefetchdecode38.py'))
                adapter=importlib.util.module_from_spec(spec)
                with patch.dict(sys.modules,fullvideo=self.m):
                    spec.loader.exec_module(adapter)
                waiting=threading.Event()
                released=threading.Event()
                adapter.cancelled=threading.Event()
                def gate(size=0):
                    if size:
                        waiting.set()
                        if adapter.cancelled.wait(.5):released.set()
                        raise InterruptedError('resource wait')
                def download(stream,path,guard,throttle):
                    if path.name==stalled:throttle(64)
                    if not waiting.wait(1):raise TimeoutError()
                    raise OSError('original media failure')
                adapter.gate=gate
                self.m.download=download
                with self.assertRaisesRegex(OSError,'original media failure'):
                    adapter.scan(BV,0,self.root,None)
                self.assertTrue(released.is_set())
                self.assertEqual(list(self.page.iterdir()),[self.pic])
    def media_fixture(self,first):
        m=self.m
        dash=m.api('play')['dash']
        prefix='https://test.bilivideo.com/'
        dash['audio']=[dict(dash['audio'][0],baseUrl=prefix+'audio')]
        dash['video'][0].update(baseUrl=prefix+'video',backupUrl=[prefix+'backup'])
        self.urls=[]
        self.closed_urls=[]
        self.in_video=False
        owner=self
        class Response:
            status_code=200
            is_redirect=False
            def __init__(self,name):
                self.name=name
                self.headers={'Content-Length':str(len(MEDIA))}
            def __enter__(self):return self
            def __exit__(self,*exc):owner.closed_urls.append(self.name)
            def iter_content(self,size):
                if self.name=='video':owner.in_video=True
                yield MEDIA
        def get(uri,**kw):
            name=uri.rsplit('/',1)[1]
            self.urls.append(name)
            response=Response(name)
            if name=='video':first(response)
            return response
        m.requests.get=get
        m.speech=lambda *a:(6,[])
        self.enterContext(patch.object(m.shutil,'disk_usage',return_value=Box(free=10**10)))

    def test_local_guard_error_is_not_a_cdn_failure(self):
        import threading
        self.media_fixture(lambda r:None)
        owner=threading.get_ident()
        def guard():
            if threading.get_ident()==owner and self.in_video:
                self.in_video=False
                raise ValueError('invalid local status')
        with self.assertRaisesRegex(ValueError,'invalid local status'):
            self.m.scan(BV,0,self.root,None,guard)
        self.assertNotIn('backup',self.urls)
        self.assertIn('video',self.closed_urls)
        self.assertEqual(self.pic.read_bytes(),b'original')

    def test_transport_error_still_uses_backup(self):
        def failure(response):raise self.m.requests.RequestException('network')
        self.media_fixture(failure)
        self.assertEqual(self.m.scan(BV,0,self.root,None)['decoded'],6)
        self.assertEqual(self.urls.count('backup'),1)

    def test_malformed_range_retries_instead_of_accepting_wrong_end(self):
        def malformed(response):
            response.status_code=206
            response.headers['Content-Range']=f'bytes 0-1/{len(MEDIA)}'
        self.media_fixture(malformed)
        self.m.scan(BV,0,self.root,None)
        self.assertEqual(self.urls.count('backup'),1)
    def test_transport_interrupted_midstream_replaces_partial_bytes(self):
        def cut(response):
            def partial(size):
                yield b'partial'
                raise self.m.requests.RequestException('read timeout')
            response.iter_content=partial
        self.media_fixture(cut)
        original=self.m.av.open
        def check(path):
            self.assertEqual(Path(path).read_bytes(),MEDIA)
            return original(path)
        self.m.av.open=check
        self.m.scan(BV,0,self.root,None)
        self.assertEqual(self.urls.count('backup'),1)
        self.assertCountEqual(self.closed_urls,['audio','video','backup'])

    def test_valid_206_without_content_length(self):
        def partial(response):
            response.status_code=206
            response.headers={'Content-Range':f'bytes 0-{len(MEDIA)-1}/{len(MEDIA)}'}
        self.media_fixture(partial)
        self.m.scan(BV,0,self.root,None)
        self.assertNotIn('backup',self.urls)

    def test_audio_error_during_video_does_not_open_backup(self):
        import threading
        started=threading.Event()
        cancelled=threading.Event()
        def hold(response):
            started.set()
            if not cancelled.wait(2):raise TimeoutError()
        self.media_fixture(hold)
        def fail(*args):
            if not started.wait(2):raise TimeoutError()
            raise ValueError('invalid audio metadata')
        self.m.speech=fail
        with self.assertRaisesRegex(ValueError,'invalid audio metadata'):
            self.m.scan(BV,0,self.root,None,cancelled=cancelled)
        self.assertNotIn('backup',self.urls)
        self.assertEqual(self.pic.read_bytes(),b'original')

    def test_local_throttle_failure_does_not_retry_transport(self):
        import threading
        owner=threading.get_ident()
        self.media_fixture(lambda r:None)
        def throttle(size):
            if threading.get_ident()==owner:raise self.m.requests.RequestException('local check')
        with self.assertRaisesRegex(self.m.requests.RequestException,'local check'):
            self.m.scan(BV,0,self.root,None,throttle=throttle)
        self.assertNotIn('backup',self.urls)
    def test_invalid_http_success_uses_backup_before_decoding(self):
        for payload in [b'<!DOCTYPE html>error',b'\xef\xbb\xbf {"error":403}',b'[]',
                        MEDIA[:-1],INIT,MEDIA+b'bad',INIT+box(b'mdat',b''),
                        INIT+b'\x00\x00\x00\x01mdat\x00\x00']:
            with self.subTest(payload=payload):
                def invalid(response):
                    response.headers={'Content-Type':'application/octet-stream'}
                    response.iter_content=lambda _:[payload[:2],payload[2:]]
                self.media_fixture(invalid)
                self.m.scan(BV,0,self.root,None)
                self.assertEqual(self.urls.count('backup'),1)
                self.assertEqual(self.closed_urls.count('video'),1)

    def test_valid_fragmented_media_without_length(self):
        large=(1).to_bytes(4,'big')+b'mdat'+(20).to_bytes(8,'big')+b'data'
        for payload in [INIT+box(b'moof',b'frag')+large,INIT+bytes(4)+b'mdatdata',
                        box(b'free',b'')+MEDIA,MEDIA+box(b'moof',b'next')+box(b'mdat',b'data')]:
            def valid(response):
                response.headers={}
                response.iter_content=lambda _:[payload[:1],payload[1:]]
            self.media_fixture(valid)
            self.m.scan(BV,0,self.root,None)
            self.assertNotIn('backup',self.urls)

    def test_error_mime_does_not_consume_body(self):
        def invalid(response):
            response.headers={'Content-Type':'Application/Problem+JSON; charset=utf-8'}
            response.iter_content=lambda _:self.fail('error body should not be read')
        self.media_fixture(invalid)
        self.m.scan(BV,0,self.root,None)
        self.assertIn('backup',self.urls)
    def test_local_ffmpeg_containers(self):
        import shutil
        import subprocess
        ffmpeg=shutil.which('ffmpeg')
        if not ffmpeg:self.skipTest('optional local ffmpeg unavailable')
        for kind,source,codec in [('video','color=black:size=64x64:rate=8','mpeg4'),
                                  ('fragmented','color=black:size=64x64:rate=8','mpeg4'),
                                  ('audio','anullsrc=r=16000:cl=mono','aac')]:
            with self.subTest(kind=kind):
                target=self.root/(kind+'.mp4')
                args=[ffmpeg,'-nostdin','-loglevel','error','-f','lavfi','-i',source,'-t','1','-c',codec]
                if kind=='fragmented':args+=['-movflags','frag_keyframe+empty_moov']
                subprocess.run(args+[str(target)],check=True,timeout=10,capture_output=True)
                self.m.check_container(target,self.m.noop)
                truncated=self.root/(kind+'-short.mp4')
                truncated.write_bytes(target.read_bytes()[:-1])
                with self.assertRaises(self.m.StreamFailure):self.m.check_container(truncated,self.m.noop)
    def test_wrong_track_or_short_duration_only_retries_failed_stream(self):
        import contextlib
        for kind,missing in [('video',True),('audio',True),('video',False),('audio',False)]:
            with self.subTest(kind=kind,missing=missing):
                self.media_fixture(lambda r:None)
                dash=self.m.api('play')['dash']
                dash['audio'][0]['backupUrl']=['https://test.bilivideo.com/alternate']
                original=self.m.av.open
                attempts=[]
                def open_media(path):
                    target='video' if Path(path).name=='v.mp4' else 'audio'
                    if target==kind and not attempts:
                        attempts.append(kind)
                        bad=[] if missing else [Box(duration=1,time_base=1)]
                        return contextlib.nullcontext(Box(streams=Box(**{target:bad})))
                    return original(path)
                with patch.object(self.m.av,'open',open_media):
                    self.m.scan(BV,0,self.root,None)
                self.assertEqual(self.urls.count('backup'),int(kind=='video'))
                self.assertEqual(self.urls.count('alternate'),int(kind=='audio'))
                self.assertEqual(self.urls.count('video'),1)
                self.assertEqual(self.urls.count('audio'),1)

    def test_complete_box_boundary_cut_and_wrong_track_on_real_media(self):
        import contextlib,shutil,subprocess,json
        from fractions import Fraction
        ffmpeg=shutil.which('ffmpeg')
        probe=shutil.which('ffprobe')
        if not ffmpeg or not probe:self.skipTest('optional local ffmpeg unavailable')
        full=self.root/'whole.mp4'
        cut=self.root/'cut.mp4'
        subprocess.run([ffmpeg,'-nostdin','-loglevel','error','-f','lavfi','-i','color=black:size=64x64:rate=8',
            '-t','6','-c:v','mpeg4','-g','8','-movflags','frag_keyframe+empty_moov',str(full)],
            check=True,capture_output=True,timeout=10)
        raw=full.read_bytes()
        boundary=raw.index(b'moof',raw.index(b'moof')+4)-4
        cut.write_bytes(raw[:boundary])
        self.m.check_container(cut,self.m.noop)
        def probe_media(path):
            result=subprocess.run([probe,'-v','error','-show_entries','stream=codec_type,duration_ts,time_base',
                '-of','json',path],check=True,capture_output=True,timeout=10)
            tracks=Box(video=[],audio=[])
            for row in json.loads(result.stdout)['streams']:
                getattr(tracks,row['codec_type']).append(Box(duration=row['duration_ts'],time_base=Fraction(row['time_base'])))
            return contextlib.nullcontext(Box(streams=tracks))
        self.m.av.open=probe_media
        self.m.check_track(full,'video',6)
        with self.assertRaisesRegex(self.m.StreamFailure,'duration'):self.m.check_track(cut,'video',6)
        with self.assertRaisesRegex(self.m.StreamFailure,'track'):self.m.check_track(full,'audio',6)
    def test_unknown_duration_defers_to_decode_and_local_errors_propagate(self):
        import contextlib
        for duration in (None,0):
            track=Box(duration=duration,time_base=1)
            self.m.av.open=lambda path:contextlib.nullcontext(Box(streams=Box(video=[track])))
            self.m.check_track('offline','video',60)
        def denied(path):raise PermissionError('local file busy')
        self.media_fixture(lambda r:None)
        self.m.av.open=denied
        with self.assertRaisesRegex(PermissionError,'local file busy'):
            self.m.scan(BV,0,self.root,None)
        self.assertNotIn('backup',self.urls)

    def test_metadata_parser_failure_retries_only_video(self):
        self.media_fixture(lambda r:None)
        original=self.m.av.open
        def malformed(path):
            if Path(path).name=='v.mp4' and 'backup' not in self.urls:
                raise self.m.av.error.InvalidDataError('broken header')
            return original(path)
        self.m.av.open=malformed
        self.assertEqual(self.m.scan(BV,0,self.root,None)['decoded'],6)
        self.assertCountEqual(self.urls,['video','audio','backup'])
    def test_truncated_video_reuses_audio_and_restarts_sampling(self):
        self.media_fixture(lambda r:None)
        speech=[]
        def transcribe(*args):
            speech.append(1)
            return 6,[[1,'ok']]
        self.m.speech=transcribe
        video=type(self.m.av.open('fake'))
        original=video.decode
        attempts=[]
        def decode(handle,**kw):
            attempts.append(1)
            if len(attempts)==1:
                yield Box(time=.25)
                return
            yield from original(handle,**kw)
        video.decode=decode
        result=self.m.scan(BV,0,self.root,None)
        self.assertEqual(result['times'],[1,2,3,4,5,6])
        self.assertEqual(result['decoded'],6)
        self.assertEqual(result['speech'],[[1,'ok']])
        self.assertEqual(len(speech),1)
        self.assertCountEqual(self.urls,['audio','video','backup'])

    def test_audio_retry_preserves_video(self):
        self.media_fixture(lambda r:None)
        self.m.api('play')['dash']['audio'][0]['backupUrl']=['https://test.bilivideo.com/alternate']
        results=iter([(1,[[0,'partial']]),(6,[[2,'complete']])])
        self.m.speech=lambda *args:next(results)
        result=self.m.scan(BV,0,self.root,None)
        self.assertEqual(result['speech'],[[2,'complete']])
        self.assertCountEqual(self.urls,['video','audio','alternate'])
        self.assertEqual(self.frames,6)

    def test_failed_video_attempt_cannot_supply_missing_backup_sheet(self):
        self.media_fixture(lambda r:None)
        original=self.m.Timeline
        attempts=[]
        class Sampling(original):
            def __init__(self,*args):
                super().__init__(*args)
                attempts.append(1)
            def consider(self,frame,t,folder):
                if len(attempts)==1:
                    (folder/'0.png').write_bytes(b'stale')
                    raise self_error('bad frame')
                self.times.append(t)
        self_error=self.m.av.error.InvalidDataError
        self.m.Timeline=Sampling
        with self.assertRaisesRegex(self.m.StreamFailure,'missing frame sheet'):
            self.m.scan(BV,0,self.root,None)
        self.assertEqual(len(attempts),2)
        self.assertEqual(list(self.page.iterdir()),[self.pic])
        self.assertEqual(self.pic.read_bytes(),b'original')
    def test_stop_after_partial_decode_prevents_next_download(self):
        self.media_fixture(lambda r:None)
        cancelled=False
        def decode(handle,**kw):
            nonlocal cancelled
            yield Box(time=1)
            cancelled=True
            raise self.m.av.error.EOFError('unexpected end')
        type(self.m.av.open('fake')).decode=decode
        def check():
            if cancelled:raise InterruptedError()
        with self.assertRaises(InterruptedError):self.m.scan(BV,0,self.root,None,check)
        self.assertNotIn('backup',self.urls)
        self.assertEqual(self.pic.read_bytes(),b'original')

    def test_non_media_recognizer_error_does_not_trigger_fallback(self):
        self.media_fixture(lambda r:None)
        self.m.api('play')['dash']['audio'][0]['backupUrl']=['https://test.bilivideo.com/alternate']
        def failed(*args):raise ValueError('invalid ASR model')
        self.m.speech=failed
        with self.assertRaisesRegex(ValueError,'invalid ASR model'):
            self.m.scan(BV,0,self.root,None)
        self.assertNotIn('alternate',self.urls)
        self.assertEqual(self.pic.read_bytes(),b'original')
    def test_primary_failure_keeps_original_quality_before_other_streams(self):
        self.media_fixture(lambda response:setattr(response,'status_code',503))
        dash=self.m.api('play')['dash']
        primary=dash['video'][0]
        prefix='https://test.bilivideo.com/'
        dash['video']=[dict(primary,height=2160,bandwidth=2000+i,baseUrl=prefix+str(i),backupUrl=[])
                       for i in range(15)]+[primary]
        self.m.scan(BV,0,self.root,None)
        self.assertEqual([u for u in self.urls if u!='audio'],['video','backup'])

    def test_quality_order_and_unique_valid_address_budget(self):
        prefix='https://test.bilivideo.com/'
        def stream(url,h,bw,codec='avc1'):
            return dict(baseUrl=prefix+url,height=h,bandwidth=bw,codecs=codec)
        best=stream('primary',720,100)
        best['backupUrl']=[None,{},'http://test.bilivideo.com/a','https://example.invalid/file',
                           prefix+'primary',prefix+'mirror',prefix+'mirror']
        playlist=[stream('4k',2160,7000),stream('other',720,50,'hev1'),stream('costly',720,200),
                  stream('lower',480,80),best,dict(baseUrl=prefix+'broken'),None]
        playlist.extend(stream(str(i),360,1000+i) for i in range(16))
        urls=self.m.stream_urls('video',playlist)
        self.assertEqual(len(urls),12)
        self.assertEqual(len(set(urls)),12)
        self.assertEqual(urls[:5],[prefix+x for x in ('primary','mirror','costly','other','lower')])
        self.assertNotIn(prefix+'4k',urls)

    def test_audio_fallback_prefers_low_bandwidth_and_handles_aliases(self):
        prefix='https://test.bilivideo.com/'
        rows=[dict(bandwidth=300,baseUrl=prefix+'large'),
              dict(bandwidth=100,base_url=prefix+'small',backup_url=[prefix+'small-backup']),
              dict(bandwidth=200,baseUrl=prefix+'middle',backupUrl=prefix+'alternate')]
        self.assertEqual(self.m.stream_urls('audio',rows),
                         [prefix+x for x in ('small','small-backup','middle','alternate','large')])

    def test_no_valid_video_starts_no_audio_download(self):
        self.media_fixture(lambda response:None)
        self.m.api('play')['dash']['video']=[]
        with self.assertRaisesRegex(self.m.StreamFailure,'video'):
            self.m.scan(BV,0,self.root,None)
        self.assertEqual(self.urls,[])
    def test_exhausted_addresses_are_bounded_and_keep_signed_queries(self):
        self.media_fixture(lambda r:None)
        video=self.m.api('play')['dash']['video'][0]
        base=video['baseUrl']
        signed=[base+'?token='+str(i) for i in range(18)]
        video['backupUrl']=[base,'https://bad.invalid/file',signed[0],*signed]
        get=self.m.requests.get
        def unavailable(uri,**kw):
            response=get(uri,**kw)
            if uri.startswith(base):response.status_code=503
            return response
        self.m.requests.get=unavailable
        with self.assertRaisesRegex(self.m.StreamFailure,'503'):
            self.m.scan(BV,0,self.root,None)
        self.assertEqual([u for u in self.urls if u!='audio'],['video']+['video?token='+str(i) for i in range(11)])
        self.assertEqual(self.pic.read_bytes(),b'original')

    def test_no_audio_starts_no_video_download(self):
        self.media_fixture(lambda r:None)
        self.m.api('play')['dash']['audio']=[dict(bandwidth=128,baseUrl='https://example.invalid/a')]
        with self.assertRaisesRegex(self.m.StreamFailure,'audio'):
            self.m.scan(BV,0,self.root,None)
        self.assertEqual(self.urls,[])
