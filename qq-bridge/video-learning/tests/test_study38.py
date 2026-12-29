"""Offline checkpoint tests. No external requests, models, or actual videos."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from PIL import Image

BV='BV0000000001'
SRC=Path(__file__).resolve().parents[1]/'state/v38/study38b.py'

class Resume(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.folder=self.root/'full'/BV/'0'
        self.folder.mkdir(parents=True)
        self.coverage=self.folder/'coverage.json'
        self.times=[1+10*i for i in range(12)]
        self.note=self.folder/'0.lesson'
        self.initial=json.dumps(dict(times=self.times[:6],scene='old',tip='old'))
        self.note.write_text(self.initial,'utf8')
        self.pic=self.folder/'1.png'
        self.meta=dict(bvid=BV,owner=dict(mid=42),pages=[dict(cid=33)],title='sample',pubdate=123,desc='')
        self.job={'chunks':1}
        self.saved=[]
        self.scans=0
        self.calls=0
        self.mod=self.load()
        self.mod.put(self.coverage,self.payload())

    def load(self):
        spec=importlib.util.spec_from_file_location('offline_study',SRC)
        m=importlib.util.module_from_spec(spec)
        stub=SimpleNamespace(scan=self.scan,recognizer=lambda:None,api=lambda _:self.meta,UID=42,D=self.root)
        pipeline=SimpleNamespace(await_ready=lambda *args:0,launch=lambda *args:None,log=lambda *a,**k:None)
        with patch.object(sys,'path',[str(SRC.parent),*sys.path]),patch.dict(sys.modules,dict(pipeline37=pipeline,media=SimpleNamespace(fetch=None),
                caption38=SimpleNamespace(ocr=lambda *a:{}),fullvideo=stub)):
            spec.loader.exec_module(m)
        return m

    def payload(self):
        return dict(page=1,cid=33,decoded=3600,groups=2,duration=120,audioSeconds=120,videoEnd=119.97,
                    times=self.times[:],segments=1,speech=[[65,'冲刺攻击']])

    def scan(self,bv,i,root,asr,guard=None):
        self.scans+=1
        self.assertNotEqual(root,self.root/'full'/BV)
        target=root/str(i)
        target.mkdir(exist_ok=True)
        for k in range(2):
            Image.new('RGB',(960,810),'navy').save(target/f'{k}.png')
        return self.payload()

    def ask(self,*args):
        self.calls+=1
        return dict(scene='scene',tip='tip',points=['action'])

    def resume(self):
        return self.mod.process(BV,self.ask,self.job,lambda:False,
                                lambda:self.saved.append(self.job.get('chunks')),float('inf'))

    def run_worker(self,draft,verified=True):
        import ast,contextlib,re,time
        tree=ast.parse((SRC.parents[1]/'v39/learning39.py').read_text('utf8'))
        tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in ('read','save','learn')]
        env=dict(SourceRejected=self.mod.SourceRejected,Path=Path,json=json,UID=42,re=re,time=time,busy=lambda:False,report=lambda state:None)
        exec(compile(tree,'worker','exec'),env)
        self.job.update(state='running',original='verified' if verified else 'accepted')
        self.review=self.root/(BV+'.full-review')
        self.review.write_text('previous','utf8')
        self.draft=self.root/(BV+'.full-draft')
        self.draft.write_text(draft,'utf8')
        with contextlib.chdir(self.root),patch.dict(sys.modules,studyfull=self.mod):
            env['learn'](BV,self.job,self.ask,{},float('inf'))

    def test_foreign_draft_never_published(self):
        for verified in (True,False):
            for mid,bv in ((41,BV),(42,'BV0000000002')):
                raw=json.dumps(dict(mid=mid,bv=bv,times=[1],observed=['foreign']))
                with self.assertRaises(self.mod.SourceRejected):self.run_worker(raw,verified)
                self.assertEqual(self.review.read_text('utf8'),'previous')
                self.assertEqual(self.draft.read_text('utf8'),raw)
                self.assertEqual(self.job['state'],'running')

    def test_changed_video_keeps_review(self):
        raw=json.dumps(self.resume())
        self.meta['pages'][0]['cid']=44
        with self.assertRaises(ValueError):self.run_worker(raw)
        self.assertEqual(self.review.read_text('utf8'),'previous')
        self.assertEqual(self.draft.read_text('utf8'),raw)

    def test_draft_rebuilt_from_lessons(self):
        stale=dict(self.resume(),observed=['wrong'],times=[2])
        for raw in (json.dumps(stale),'{', 'null'):
            self.job={}
            self.run_worker(raw)
            self.assertEqual(self.mod.get(self.review),dict(bv=BV,times=self.times,observed=['old','tip']))
            self.assertEqual(self.job['chunks'],2)
            self.assertTrue(self.job['full'])
            self.assertEqual(self.calls,1)

    def long_video(self,count=21):
        times=list(range(count*6))
        self.mod.put(self.coverage,dict(self.payload(),groups=count,times=times,
                     duration=count*6,audioSeconds=count*6,videoEnd=count*6))
        for k in range(count):
            self.mod.put(self.folder/f'{k}.lesson',dict(times=times[6*k:6*k+6],scene='scene',tip=str(k)))

    def test_batch_reuse_and_invalidation(self):
        self.long_video()
        first=self.resume()
        self.assertEqual(self.calls,3)
        self.assertEqual(first,self.resume())
        self.assertEqual(self.calls,3)
        self.mod.put(self.note,dict(self.mod.get(self.note),tip='changed'))
        self.resume()
        self.assertEqual(self.calls,4)
        cache=self.folder.parent/'brief-0-1.json'
        self.mod.put(cache,dict(self.mod.get(cache),tip='changed'))
        self.assertEqual(self.resume()['observed'],first['observed'])
        self.assertEqual(self.calls,5)
        cache.write_bytes(b'{')
        self.resume()
        self.assertEqual(self.calls,6)
        self.meta['pages'][0]['cid']=77
        self.mod.put(self.coverage,dict(self.mod.get(self.coverage),cid=77))
        self.resume()
        self.assertEqual(self.calls,9)

    def test_invalid_summary_preserves_completed_batches(self):
        self.long_video()
        ask=self.ask
        self.ask=lambda *args:ask(*args) if not self.calls else {'tip':'  '}
        with self.assertRaisesRegex(ValueError,'invalid summary'):self.resume()
        self.assertFalse(self.job.get('full'))
        self.assertFalse((self.folder.parent/'brief-0-1.json').exists())
        self.ask=ask
        self.assertEqual(self.resume()['observed'],['tip']*3)
        self.assertEqual(self.calls,3)

    def test_multilevel_resume(self):
        self.long_video(101)
        ask=self.ask
        def interrupt(*args):
            if self.calls==9:raise InterruptedError()
            return ask(*args)
        self.ask=interrupt
        with self.assertRaises(InterruptedError):self.resume()
        self.assertFalse(self.job.get('full'))
        self.ask=ask
        self.assertEqual(len(self.resume()['observed']),2)
        self.assertEqual(self.calls,13)
        self.resume()
        self.assertEqual(self.calls,13)
        self.mod.put(self.note,dict(self.mod.get(self.note),tip='updated'))
        self.resume()
        self.assertEqual(self.calls,15)

    def test_yield_after_checkpoint_prevents_prefetch(self):
        self.long_video()
        launches=[]
        self.mod.pipeline.launch=launches.append
        with self.assertRaises(InterruptedError):
            self.mod.process(BV,self.ask,self.job,lambda:bool(self.saved),
                             lambda:self.saved.append(1),float('inf'))
        self.assertEqual(launches,[])
        self.assertEqual(self.calls,0)

    def test_stop_before_compact_retry_keeps_sheet(self):
        def first(*args):
            self.calls+=1
            return {}
        with self.assertRaises(InterruptedError):
            self.mod.process(BV,first,self.job,lambda:self.calls>0,lambda:None,float('inf'))
        self.assertEqual(self.calls,1)
        self.assertTrue(self.pic.exists())
        self.assertFalse((self.folder/'1.lesson').exists())
        self.assertEqual(self.note.read_text('utf8'),self.initial)
        self.resume()
        self.assertEqual((self.scans,self.calls),(1,2))

    def test_missing_sheet_preserves_completed_work(self):
        self.resume()
        self.assertEqual((self.scans,self.calls),(1,1))
        self.assertEqual(self.note.read_text('utf8'),self.initial)
        self.assertNotIn('speech',self.mod.get(self.coverage))
        self.assertEqual(self.mod.get(self.folder/'1.lesson')['signals'],['冲刺攻击'])

    def test_invalid_sheet_never_reaches_model(self):
        self.pic.write_bytes(b'broken')
        self.resume()
        self.assertEqual((self.scans,self.calls),(1,1))

    def test_keep_filtered_signal_positions(self):
        self.meta['subtitle']=dict(list=[dict(lan='zh-CN',subtitle_url='fixture')])
        self.mod.fetch=lambda url:json.dumps(dict(body=[
            {'from':71,'content':'微信123456冲刺攻击'},
            {'from':72.5,'content':'先冲刺再普攻'}]))
        self.resume()
        note=self.mod.get(self.folder/'1.lesson')
        self.assertEqual(note['signals'],['冲刺攻击','先冲刺再普攻'])
        self.assertEqual(note['signalPositions'],[['speech',65],['subtitle',72.5]])

    def test_removed_speech_can_be_restored(self):
        d=self.payload()
        d.pop('speech')
        self.mod.put(self.coverage,d)
        self.resume()
        self.assertEqual(self.scans,1)
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_existing_note_timestamp_mismatch_stops_early(self):
        self.note.write_text(json.dumps(dict(times=self.times[6:],tip='wrong',scene='x')),'utf8')
        Image.new('RGB',(960,810)).save(self.pic)
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual((self.scans,self.calls),(0,0))
        self.assertTrue(self.pic.exists())
        self.assertNotIn('full',self.job)

    def test_timeout_restarts_without_rescanning(self):
        Image.new('RGB',(960,810)).save(self.pic)
        with patch.object(self,'ask',side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):self.resume()
        self.assertTrue(self.pic.exists())
        self.mod=self.load()
        self.resume()
        self.resume()
        self.assertEqual((self.scans,self.calls),(0,1))
        self.assertEqual(self.note.read_text('utf8'),self.initial)
        self.assertNotIn(0,self.saved)

    def test_redecode_changes_only_missing_window_times(self):
        def changed(*args):
            d=self.scan(*args)
            d['times']=[x+1 for x in d['times']]
            return d
        self.mod.scan=changed
        self.resume()
        saved=self.mod.get(self.coverage)
        self.assertEqual(saved['times'][:6],self.times[:6])
        self.assertEqual(saved['times'][6:],[x+1 for x in self.times[6:]])
        self.assertEqual(self.mod.get(self.folder/'1.lesson')['times'],saved['times'][6:])
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_interrupted_metadata_commit_requires_repair_on_restart(self):
        before=self.coverage.read_bytes()
        with patch.object(self.mod,'put',side_effect=OSError('disk full')):
            with self.assertRaises(OSError):self.resume()
        self.assertTrue((self.folder/'repair.pending').exists())
        self.assertEqual(self.coverage.read_bytes(),before)
        self.assertEqual(self.calls,0)
        self.mod=self.load()
        self.resume()
        self.assertEqual((self.scans,self.calls),(2,1))
        self.assertFalse((self.folder/'repair.pending').exists())
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_wrong_cid_does_not_replace_anything(self):
        before=self.coverage.read_bytes()
        def changed(*args):
            return dict(self.scan(*args),cid=55)
        self.mod.scan=changed
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual(self.calls,0)
        self.assertFalse(self.pic.exists())
        self.assertEqual(self.coverage.read_bytes(),before)
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_no_speech_needs_no_audio_recovery(self):
        d=dict(self.payload(),segments=0)
        d.pop('speech')
        self.mod.put(self.coverage,d)
        Image.new('RGB',(960,810)).save(self.pic)
        self.resume()
        self.assertEqual(self.scans,0)
        self.assertEqual(self.mod.get(self.folder/'1.lesson')['signals'],[])

    def test_orphaned_notes_are_protected(self):
        self.coverage.unlink()
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual((self.scans,self.calls),(0,0))
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_foreign_producer_even_when_job_already_marked(self):
        self.job['prefetched']=True
        self.mod.put(self.coverage,dict(self.payload(),prefetched=True,producer='BV0000000002',preparedAt=1))
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual((self.calls,self.scans),(0,0))
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_unstarted_prefetch_recovers_wrong_cid_in_isolation(self):
        self.note.unlink()
        self.job={}
        self.mod.put(self.coverage,dict(self.payload(),cid=123,prefetched=True,producer=BV,preparedAt=10))
        self.resume()
        self.assertEqual((self.calls,self.scans),(2,1))
        self.assertEqual(self.mod.get(self.coverage)['cid'],33)
        self.assertFalse(self.job.get('prefetched'))
        self.assertEqual(self.job['chunks'],2)

    def test_prefetch_with_notes_never_rebinds_cid(self):
        self.mod.put(self.coverage,dict(self.payload(),cid=123,prefetched=True,producer=BV,preparedAt=10))
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual((self.calls,self.scans),(0,0))
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_private_decoder_is_found_without_site_packages(self):
        import shutil,subprocess
        modules=self.root/'isolated'
        decoder=modules/'decoder'
        decoder.mkdir(parents=True)
        shutil.copyfile(SRC.with_name('repair38.py'),modules/'repair38.py')
        (decoder/'PIL.py').write_text('Image = 37')
        code="import sys;sys.path.insert(0,sys.argv[1]);import repair38;assert repair38.Image==37"
        subprocess.run([sys.executable,'-I','-S','-B','-c',code,str(modules)],check=True)

    def test_bad_counts_speech_and_time_types_protect_notes(self):
        variants=[dict(decoded=x) for x in (0,-1,True,3,3.5,'60',None)]
        variants.extend([dict(segments=True),dict(speech=[[False,'text']]),
                         dict(speech=[[5,'   ']]),dict(page=True),
                         dict(speech=[[70,'a'],[20,'b']],segments=2),
                         dict(prefetched='false',producer=BV,preparedAt=1),
                         dict(producer='BV0000000002'),
                         dict(times=[False,*self.times[1:]])])
        for patch_data in variants:
            with self.subTest(patch_data=patch_data):
                self.mod.put(self.coverage,dict(self.payload(),**patch_data))
                with self.assertRaises(ValueError):self.resume()
                self.assertEqual(self.note.read_text('utf8'),self.initial)
                self.assertEqual((self.scans,self.calls),(0,0))

    def test_legacy_raw_speech_infers_missing_count(self):
        d=self.payload()
        del d['segments']
        self.mod.put(self.coverage,d)
        Image.new('RGB',(960,810)).save(self.pic)
        self.resume()
        self.assertEqual(self.job['speechSegments'],1)
        self.assertEqual(self.scans,0)
        self.assertEqual(self.mod.get(self.coverage)['segments'],1)

    def test_missing_decoded_count_never_overwrites_a_note(self):
        d=self.payload()
        del d['decoded']
        self.mod.put(self.coverage,d)
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual((self.scans,self.calls),(0,0))

    def test_missing_prefetch_owner_cannot_claim_existing_work(self):
        self.mod.put(self.coverage,dict(self.payload(),prefetched=True,preparedAt=10))
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual((self.scans,self.calls),(0,0))
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_fresh_incomplete_decoder_output_is_never_committed(self):
        self.coverage.unlink()
        self.note.unlink()
        self.mod.scan=lambda *args:dict(self.payload(),decoded=0)
        with self.assertRaises(ValueError):self.resume()
        self.assertFalse(self.coverage.exists())
        self.assertEqual(self.calls,0)

    def test_invalid_unstarted_cache_can_recover_preserving_completed_page(self):
        self.note.unlink()
        self.job={}
        self.mod.put(self.coverage,dict(self.payload(),prefetched=True,preparedAt=10))
        self.resume()
        self.assertEqual((self.calls,self.scans),(2,1))
        self.assertFalse(self.job.get('prefetched'))
        self.resume()
        self.assertEqual((self.calls,self.scans),(2,1))

    def two_pages(self):
        self.meta['pages'].append(dict(cid=55))
        self.mod.put(self.folder/'1.lesson',dict(times=self.times[6:],tip='old',scene='done'))
        second=self.folder.parent/'1'
        second.mkdir()
        self.mod.put(second/'coverage.json',dict(self.payload(),page=2,cid=55))
        self.mod.put(second/'0.lesson',dict(times=self.times[:6],tip='old',scene='done'))
        Image.new('RGB',(960,810)).save(second/'1.png')
        self.job.update(page=2,pages=2,decoded=7200,speechSegments=2,duration=240,chunks=3)
        return second

    def test_resume_second_page_never_persists_regression(self):
        second=self.two_pages()
        before=dict(self.job)
        snapshots=[]
        def save():
            snapshots.append(self.job.copy())
        with patch.object(self,'ask',side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                self.mod.process(BV,self.ask,self.job,lambda:False,save,float('inf'))
        self.assertTrue(snapshots)
        for snapshot in snapshots:
            for key in before:
                self.assertGreaterEqual(snapshot[key],before[key],key)
        self.mod=self.load()
        self.resume()
        self.assertEqual(self.calls,1)
        self.assertEqual(self.scans,0)
        self.assertEqual(self.job['chunks'],4)
        self.assertEqual(self.job['decoded'],7200)
        self.assertEqual(self.job['duration'],240)
        self.assertEqual(self.job['speechSegments'],2)
        self.assertTrue((second/'1.lesson').exists())
        self.assertTrue(self.job['full'])

    def test_removed_page_does_not_mark_job_complete(self):
        second=self.two_pages()
        self.meta['pages'].pop()
        old=dict(self.job)
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual(old,self.job)
        self.assertEqual(self.saved,[])
        self.assertTrue((second/'0.lesson').exists())

    def test_changed_second_cid_detected_before_touching_first(self):
        self.two_pages()
        self.meta['pages'][1]['cid']=77
        before=self.coverage.read_bytes()
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual(self.saved,[])
        self.assertEqual(self.coverage.read_bytes(),before)

    def test_extra_lesson_prevents_false_completion(self):
        self.mod.put(self.folder/'2.lesson',dict(times=self.times[:6],tip='stale'))
        Image.new('RGB',(960,810)).save(self.pic)
        with self.assertRaises(ValueError):self.resume()
        self.assertTrue(self.pic.exists())
        self.assertNotIn('full',self.job)

    def test_empty_page_list_does_not_publish(self):
        self.meta['pages']=[]
        with self.assertRaises(ValueError):self.resume()
        self.assertNotIn('full',self.job)

    def test_impossible_chunk_count_cannot_mark_complete(self):
        self.job['chunks']=9
        Image.new('RGB',(960,810)).save(self.pic)
        with self.assertRaises(ValueError):self.resume()
        self.assertNotIn('full',self.job)

    def test_append_page_keeps_completed_prefix_and_restarts_cleanly(self):
        self.two_pages()
        self.resume()
        self.assertEqual(self.job['chunks'],4)
        self.meta['pages'].append(dict(cid=66))
        self.job.pop('full')
        scanned=[]
        def decode(bv,i,root,asr,guard=None):
            scanned.append(i)
            target=root/str(i)
            for k in range(2):
                Image.new('RGB',(960,810),'green').save(target/f'{k}.png')
            return dict(self.payload(),page=3,cid=66)
        self.mod.scan=decode
        result=self.resume()
        self.assertEqual(scanned,[2])
        self.assertEqual(result['times'],self.times*3)
        self.assertEqual((self.job['page'],self.job['pages'],self.job['chunks']),(3,3,6))
        self.assertEqual((self.job['duration'],self.job['decoded'],self.job['speechSegments']),(360,10800,3))
        self.mod=self.load()
        self.resume()
        self.assertEqual(self.calls,3)
        self.assertEqual(self.scans,0)
        self.assertEqual(self.note.read_text('utf8'),self.initial)

    def test_duplicate_page_identity_rejected_before_any_changes(self):
        self.meta['pages'].append(dict(cid=33))
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual(self.saved,[])
        self.assertEqual((self.calls,self.scans),(0,0))

    def test_orphaned_page_directory_is_protected_without_saved_job_count(self):
        orphan=self.folder.parent/'3'
        orphan.mkdir()
        (orphan/'0.lesson').write_text('protected')
        with self.assertRaises(ValueError):self.resume()
        self.assertEqual((orphan/'0.lesson').read_text(),'protected')
        self.assertEqual(self.saved,[])

if __name__=='__main__':unittest.main()
