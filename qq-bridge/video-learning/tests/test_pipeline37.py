"""No real PIDs, OS scheduler, network or video files are used."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from types import SimpleNamespace
from unittest.mock import Mock,patch
import sys

HERE=Path(__file__).resolve().parents[1]/'state/v37'
NOW='BV1234567890'
NEXT='BV1234567891'
OTHER='BV1234567892'

class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        spec=importlib.util.spec_from_file_location('test_pipe',HERE/'pipeline37.py')
        self.pipe=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.pipe)
        imports=patch.object(sys,'path',[str(HERE.parent/'v38'),*sys.path])
        imports.start()
        self.addCleanup(imports.stop)
        self.pipe.D=self.root
        self.elapsed=0
        self.pipe.time=SimpleNamespace(monotonic=lambda:self.elapsed,sleep=self.tick)
        self.proc=Mock()
        self.proc.is_running.return_value=True
        self.proc.cmdline.return_value=['python','-B','-X','utf8',str(self.root/'prefetch37.py'),NEXT,NOW]
        self.proc.create_time.return_value=500
        self.pipe.psutil=SimpleNamespace(Process=Mock(return_value=self.proc),Error=OSError)
        self.child=Mock(pid=20)
        self.child.poll.return_value=None
        self.spawn=Mock(return_value=self.child)
        self.pipe.subprocess=SimpleNamespace(Popen=self.spawn,CREATE_NO_WINDOW=1,IDLE_PRIORITY_CLASS=2,DEVNULL=None)
        self.file=self.root/'prefetch37.json'
    def tick(self,n):self.elapsed+=n
    def state(self,**kwargs):
        info=dict(pid=20,stage='preparing',bv=NEXT,current=NOW,at=501)
        info.update(kwargs)
        self.file.write_text(json.dumps(info),'utf8')
    def launch(self):
        self.pipe.plan(NEXT)
        self.pipe.launch(NOW)
    def wait(self,guard=lambda:None):
        return self.pipe.await_ready(NEXT,guard,timeout=3)

    def test_startup_window_uses_local_child(self):
        self.launch()
        self.launch()
        self.spawn.assert_called_once()
        self.assertEqual(self.wait(),3)
        self.child.poll.return_value=1
        self.assertEqual(self.wait(),0)
    def test_unrelated_process_cannot_block_foreground(self):
        self.state()
        args=self.proc.cmdline.return_value
        for offset,replacement in [(-1,OTHER),(-2,OTHER),(-3,str(self.root/'other'/'prefetch37.py'))]:
            changed=args.copy()
            changed[offset]=replacement
            self.proc.cmdline.return_value=changed
            with self.subTest(index=offset):self.assertEqual(self.wait(),0)
    def test_recycled_pid(self):
        self.state(at=200)
        self.assertEqual(self.wait(),0)
    def test_invalid_status_cannot_hold_queue(self):
        for malformed in [None,[],{'stage':'preparing','pid':True,'bv':NEXT,'current':NOW}]:
            self.file.write_text(json.dumps(malformed),'utf8')
            with self.subTest(data=malformed):self.assertEqual(self.wait(),0)
    def test_restart_recognizes_existing_producer_and_busy_yields(self):
        self.state(stage='yield')
        self.launch()
        self.spawn.assert_not_called()
        def guard():raise InterruptedError()
        with self.assertRaises(InterruptedError):self.wait(guard)
        self.proc.is_running.return_value=False
        self.assertEqual(self.wait(),0)
    def test_failed_or_completed_prefetch_does_not_wait(self):
        self.state(stage='fallback')
        self.assertEqual(self.wait(),0)
        self.state()
        folder=self.root/'full'/NEXT/'0'
        folder.mkdir(parents=True)
        (folder/'coverage.json').write_text('{}')
        self.assertEqual(self.wait(),0)
        self.launch()
        self.spawn.assert_not_called()
    def test_ready_marker_without_manifest_cannot_occupy_slot(self):
        old=self.root/'full'/OTHER/'0'
        old.mkdir(parents=True)
        (old/'0.png').write_bytes(b'partial')
        self.state(stage='ready',bv=OTHER)
        self.launch()
        self.spawn.assert_called_once()

    def test_ready_slot_only_blocks_for_usable_unconsumed_data(self):
        old=self.root/'full'/OTHER/'0'
        old.mkdir(parents=True)
        self.state(stage='ready',bv=OTHER)
        def write_job(state):
            (self.root/'progress.json').write_text(json.dumps(dict(jobs={OTHER:dict(state=state)})))
        write_job('queued')
        meta=dict(prefetched=True,producer=OTHER,preparedAt=1,cid=12,page=1,duration=6,decoded=180,segments=0,
                  audioSeconds=6,videoEnd=5.99,times=list(range(6)),groups=1)
        (old/'coverage.json').write_text(json.dumps(meta))
        Image.new('RGB',(960,810)).save(old/'0.png')
        self.launch()
        self.spawn.assert_not_called()
        write_job('failed')
        self.launch()
        self.spawn.assert_called_once()
        self.pipe.child=None
        self.spawn.reset_mock()
        write_job('queued')
        (old/'0.png').write_bytes(b'broken')
        self.launch()
        self.spawn.assert_called_once()

    def test_control_flags_prevent_new_children(self):
        for name in ('pause','stop35','stop37','no-prefetch'):
            flag=self.root/name
            flag.touch()
            self.launch()
            flag.unlink()
            with self.subTest(name=name):self.spawn.assert_not_called()
            self.spawn.reset_mock()
            self.pipe.child=None

class Producer(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        self.dir=root/'learner'
        self.dest=self.dir/'full'/NEXT/'0'
        origin=self.dir/'full'/NOW/'0'
        origin.mkdir(parents=True)
        (origin/'coverage.json').write_text('{}')
        self.jobs=self.dir/'progress.json'
        self.initial=json.dumps(dict(jobs={NOW:dict(state='working'),NEXT:dict(state='queued')}))
        self.jobs.write_text(self.initial)
        self.vision=root/'brain-v2'/'vision-status.json'
        self.vision.parent.mkdir()
        self.vision.write_text('{"pending":0}')
        spec=importlib.util.spec_from_file_location('test_producer',HERE/'prefetch37.py')
        self.m=importlib.util.module_from_spec(spec)
        self.lock=Mock()
        self.clock=0
        self.decoder=SimpleNamespace(scan=Mock(side_effect=self.scan),recognizer=lambda:None)
        imports=patch.object(sys,'path',[str(HERE.parent/'v38'),*sys.path])
        imports.start()
        self.addCleanup(imports.stop)
        modules=patch.dict(sys.modules,{'msvcrt':SimpleNamespace(locking=self.lock,LK_NBLCK=1),
                                       'decoding37':self.decoder})
        modules.start()
        self.addCleanup(modules.stop)
        spec.loader.exec_module(self.m)
        self.m.D=self.dir
        proc=Mock()
        proc.cpu_affinity.return_value=list(range(8))
        self.m.psutil=SimpleNamespace(Process=lambda:proc,IDLE_PRIORITY_CLASS=0,IOPRIO_VERYLOW=0,
            virtual_memory=lambda:SimpleNamespace(available=36*1024**3),cpu_percent=lambda:1)
        self.m.shutil=SimpleNamespace(disk_usage=lambda _:SimpleNamespace(free=40*1024**3))
        self.m.time=SimpleNamespace(time=lambda:500+self.clock,monotonic=lambda:self.clock,sleep=self.tick)
        self.m.wait_for_cancel=lambda event,seconds:self.m.time.sleep(seconds)

    def tick(self,n):
        self.clock+=n
        self.vision.write_text('{"pending":0}')

    def scan(self,bv,page,root,asr):
        self.assertFalse(self.dest.exists())
        (root/'0').mkdir()
        Image.new('RGB',(960,810),'navy').save(root/'0'/'0.png')
        return dict(groups=1,page=1,cid=1,times=list(range(6)),duration=6,audioSeconds=6,videoEnd=5.99,speech=[],decoded=180)

    def prepare(self):
        self.m.prepare(NEXT,NOW)
        self.assertEqual(self.jobs.read_text(),self.initial)
        self.assertEqual(list(self.dir.glob('stage37-*')),[])

    def test_busy_image_queue_yields_then_hands_over_once(self):
        self.vision.write_text('{"pending":2}')
        self.prepare()
        self.prepare()
        self.decoder.scan.assert_called_once()
        log=[json.loads(s)['stage'] for s in (self.dir/'pipeline37.jsonl').read_text().splitlines()]
        self.assertEqual(log,['preparing','yield','resumed','ready'])
        self.assertEqual(self.m.read(self.dest/'coverage.json')['producer'],NEXT)

    def test_locked_or_cancelled_before_start(self):
        self.lock.side_effect=OSError()
        self.prepare()
        self.lock.side_effect=None
        (self.dir/'pause').touch()
        self.prepare()
        self.decoder.scan.assert_not_called()

    def test_stop_during_sheet_validation_cannot_publish(self):
        import repair38
        def stop(path):
            (self.dir/'stop35').touch()
            return True
        with patch.object(repair38,'valid_sheet',side_effect=stop):
            self.prepare()
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.m.read(self.dir/'prefetch37.json')['stage'],'fallback')

    def test_stop_reaches_both_threads_inside_throttle_window(self):
        def interrupt(*args):
            result=self.scan(*args)
            (self.dir/'stop35').touch()
            for _ in range(2):
                with self.assertRaises(InterruptedError):self.decoder.gate()
            return result
        self.decoder.scan.side_effect=interrupt
        self.prepare()
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.m.read(self.dir/'prefetch37.json')['reason'],'InterruptedError')

    def test_disable_while_yielding(self):
        self.vision.write_text('{"pending":1}')
        def stop(seconds):
            self.tick(seconds)
            (self.dir/'no-prefetch').touch()
        self.m.time.sleep=stop
        self.prepare()
        self.decoder.scan.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_both_waiters_release_mutex_and_observe_cancel(self):
        import threading
        from concurrent.futures import ThreadPoolExecutor
        barrier=threading.Barrier(2,timeout=2)
        def wait(event,seconds):
            barrier.wait()
            event.set()
            raise InterruptedError()
        self.m.wait_for_cancel=wait
        def scan(*args):
            self.clock+=1
            self.vision.write_text('{"pending":1}')
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures=[pool.submit(self.decoder.gate) for _ in range(2)]
                for result in futures:result.result(timeout=3)
        self.decoder.scan.side_effect=scan
        self.prepare()
        self.assertTrue(self.decoder.cancelled.is_set())
        self.assertEqual(self.m.read(self.dir/'prefetch37.json')['reason'],'InterruptedError')
        self.assertFalse(self.dest.exists())

    def test_bandwidth_slots_are_shared_and_interruptible(self):
        delays=[]
        def wait(event,seconds):
            delays.append(seconds)
            if len(delays)==2:event.set()
        self.m.wait_for_cancel=wait
        def scan(*args):
            for i in range(3):self.decoder.gate(262144)
        self.decoder.scan.side_effect=scan
        self.prepare()
        self.assertEqual(delays,[.05,.1])
        self.assertEqual(self.m.read(self.dir/'prefetch37.json')['reason'],'InterruptedError')
        self.assertFalse(self.dest.exists())

    def test_foreground_claim_is_never_overwritten(self):
        def race(*args):
            r=self.scan(*args)
            self.dest.mkdir(parents=True)
            (self.dest/'0.lesson').write_text('original')
            return r
        self.decoder.scan.side_effect=race
        self.prepare()
        self.assertEqual((self.dest/'0.lesson').read_text(),'original')
        self.assertFalse((self.dest/'coverage.json').exists())
        self.assertEqual(self.m.read(self.dir/'prefetch37.json')['stage'],'fallback')

    def test_corrupt_sheet_and_nonmonotonic_timestamps_are_not_ready(self):
        for kind in ['png','times','speech']:
            def damaged(*args):
                r=self.scan(*args)
                if kind=='png':(args[2]/'0'/'0.png').write_bytes(b'broken')
                if kind=='times':r['times'][4]=2
                if kind=='speech':r['speech']=[[6.0,None]]
                return r
            self.decoder.scan.side_effect=damaged
            self.prepare()
            self.assertFalse(self.dest.exists(),kind)
            self.assertEqual(self.m.read(self.dir/'prefetch37.json')['stage'],'fallback')

    def test_error_or_empty_coverage_does_not_publish(self):
        for failure in [TimeoutError(),dict(groups=0,page=1,cid=1,times=[],speech=[],decoded=0)]:
            self.decoder.scan.side_effect=[failure]
            self.prepare()
            self.assertFalse(self.dest.exists())
            self.assertEqual(self.m.read(self.dir/'prefetch37.json')['stage'],'fallback')

if __name__=='__main__':unittest.main()
