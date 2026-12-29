"""Exercise publication failures with isolated files and fake upstream gates."""
import importlib.util
import json
import os
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]/'state/v39/review39.py'

class Crash(BaseException): pass

class RejectedCoachCards(ValueError):
 def __init__(self,videos):
  super().__init__('rejected coach cards')
  self.videos=videos

class PublishTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.dir=self.root/'v39'
        self.dir.mkdir()
        (self.root/'v38').mkdir()
        self.paths=['verified35.json','approved.json','v39/published.json','v38/published.json']
        for path in self.paths:self.save(path,{'old':1})
        self.save('v39/published.json',dict(review={'old':{}}))
        self.original=self.snapshot()
        self.save('v39/summary.json',{'review':{'bv':{}},'missing':[]})
        self.attempt=None
        self.error=OSError
        self.cards={'old':dict(verified=True,version=38,refs=['local'])}
        self.short={'new':1}
        self.module=self.load()

    def snapshot(self):
        return [(self.root/path).read_bytes() for path in self.paths]
    def read(self,path):
        return json.loads((self.root/path).read_text('utf8'))
    def save(self,path,value):
        p=self.root/path
        if getattr(self,'attempt',None)==p:
            self.attempt=None
            raise self.error()
        t=p.with_suffix('.new')
        t.write_text(json.dumps(value),'utf8')
        t.replace(p)
    def load(self):
        spec=importlib.util.spec_from_file_location('isolated',SOURCE)
        mod=importlib.util.module_from_spec(spec)
        stub=SimpleNamespace(D=self.root,B=self.root,UID=42,read=self.read,save=self.save,busy=lambda:False)
        ex=SimpleNamespace(build=lambda **kw:({},dict(audit={'bv':{}})),validate=lambda x:[])
        coach=SimpleNamespace(build=lambda *a,**kw:(self.cards,self.short),O=self.dir,sha=None,RejectedCoachCards=RejectedCoachCards)
        with patch.dict(sys.modules,dict(worker=stub,extract38=ex,coach39=coach,
             mine39=SimpleNamespace(mine=None),media=SimpleNamespace(api=None))):
            spec.loader.exec_module(mod)
        mod.subprocess=SimpleNamespace(run=lambda *a,**kw:SimpleNamespace(returncode=0))
        return mod

    def setup_batch(self):
        self.bad='BV0000000001'
        self.good='BV1KDiqB6E86'
        m=self.module
        self.save('progress.json',dict(jobs={b:dict(full=True,state='review') for b in (self.bad,self.good)}))
        m.ingest=lambda *args:True
        m.extract38.build=lambda eligible:({},dict(audit=dict.fromkeys(eligible)))
        self.builds=[]
        def build(base,eligible):
            self.builds.append(eligible)
            cards=dict(self.cards)
            for b in eligible-{'old'}:
                cards[b]=dict(self.cards['old'],bv=b,kind='coach-alternative' if b==self.bad else 'coach-summary',
                              topic='盾三慧特',game=1,weapon='盾3',page=1,start=65,mid=95452931,source='a'*64,
                              tip='这局第三层才补到慧冲和慧大。' if b==self.bad else '盾三慧特先拿神圣乱舞，把飞盾留在怪群中反弹飞弹。')
            self.save(self.dir/'candidate.json',cards)
            self.save(self.dir/'summary.json',dict(review=dict.fromkeys(eligible),missing=[]))
            return cards,self.short
        m.build=build

    def test_rejected_candidate_rebuilds_remaining_batch(self):
        self.setup_batch()
        self.save('linked35.json',{})
        def run(*args,**kw):
            self.assertEqual(self.snapshot(),self.original)
            return subprocess.run(['node',str(SOURCE.with_name('qa39.mjs'))],cwd=self.root,**kw)
        self.module.subprocess.run=run
        self.assertEqual(self.module.review(None),1)
        self.assertEqual(self.builds,[{'old',self.good,self.bad},{'old',self.good}])
        self.assertEqual(set(self.read('verified35.json')),{'old',self.good})
        self.assertEqual(set(self.read('v39/published.json')['review']),{'old',self.good})
        self.assertEqual(set(self.read('v39/review-retries.json')),{self.bad})

    def test_bad_summary_does_not_block_unrelated_alternative(self):
        self.setup_batch()
        self.save('linked35.json',{})
        build=self.module.build
        def mixed(base,eligible):
            cards,short=build(base,eligible)
            if self.bad in cards:
                # A valid-looking but incorrectly attributed non-benchmark topic.
                cards[self.bad].update(kind='coach-summary',topic='盾三酒特',
                                       tip='盾三酒特用飞盾压住厚血目标，让醉酒持续叠加。')
            cards[self.good].update(kind='coach-alternative',
                                    tip='缺慧冲先靠架盾挡正面飞弹，慧特没出就改冰特控场。')
            self.save(self.dir/'candidate.json',cards)
            return cards,short
        self.module.build=mixed
        self.module.subprocess.run=lambda *a,**kw:subprocess.run(
            ['node',str(SOURCE.with_name('qa39.mjs'))],cwd=self.root,**kw)
        self.assertEqual(self.module.review(None),1)
        self.assertEqual(self.builds,[{'old',self.good,self.bad},{'old',self.good}])
        self.assertEqual(set(self.read('v39/answers.json')['cards']),{'old',self.good})
        self.assertEqual(set(self.read('v39/review-retries.json')),{self.bad})

    def test_gate_reports_both_card_types_in_one_pass(self):
        self.setup_batch()
        self.save('linked35.json',{})
        cards,_=self.module.build({},eligible={self.good,self.bad})
        cards[self.good]['topic']='盾三酒特'
        self.save('v39/candidate.json',cards)
        result=subprocess.run(['node',str(SOURCE.with_name('qa39.mjs'))],cwd=self.root,
                              capture_output=True,timeout=10)
        self.assertEqual(result.returncode,42)
        self.assertEqual(set(json.loads(result.stdout)),{self.bad,self.good})

    def test_mixed_rejections_count_once_per_video(self):
        self.setup_batch()
        build=self.module.build
        def mixed(base,eligible):
            cards,short=build(base,eligible)
            if self.bad in cards:
                cards['summary']=dict(cards[self.bad],kind='coach-summary')
            return cards,short
        self.module.build=mixed
        def run(*args,**kwargs):
            if len(self.builds)==1:
                return SimpleNamespace(returncode=42,stdout=json.dumps([self.bad,'summary']).encode())
            return SimpleNamespace(returncode=0)
        self.module.subprocess.run=run
        self.assertEqual(self.module.review(None),1)
        retries=self.read('v39/review-retries.json')
        self.assertEqual(retries[self.bad]['tries'],1)
        self.assertEqual(retries[self.bad]['reason'],'publish:RejectedCoachCards')

    def test_existing_summary_rejection_cannot_be_attributed_to_new_video(self):
        self.setup_batch()
        self.cards['old'].update(kind='coach-summary',bv=self.good)
        self.module.subprocess.run=lambda *a,**kw:SimpleNamespace(
            returncode=42,stdout=json.dumps([self.bad,'old']).encode())
        self.assertEqual(self.module.review(None),0)
        self.assertEqual(self.snapshot(),self.original)
        self.assertEqual(len(self.builds),1)
        self.assertEqual({x['reason'] for x in self.read('v39/review-retries.json').values()},
                         {'publish:ValueError'})

    def generation_batch(self,fault):
        profiles=json.loads((SOURCE.parents[2]/'src/v310-profiles.json').read_text('utf-8-sig'))
        bad,good=[next(p for p in profiles if p['topic']==topic) for topic in ('盾三冰特','盾三慧特')]
        self.save('v39/published.json',dict(review={}))
        self.save('verified35.json',{})
        self.save('approved.json',{})
        self.save('linked35.json',{})
        sources={}
        for profile in (bad,good):
            b=profile['bv']
            sources[b]=dict(bv=b,mid=95452931,title=profile['anchor'],desc='',segments=1)
            self.save(self.dir/(b+'.six'),dict(bv=b,mid=95452931,examined=1,fields={}))
        if fault=='length':bad['parts'][0]='普攻'*100
        if fault=='anchor':bad['anchor']='缺少原文依据'
        if fault=='gate':bad['parts'][4]='这局第三层才拿到慧冲'
        self.save('profiles39.json',[bad,good])
        self.save(self.dir/'sources.json',sources)
        self.save('progress.json',dict(jobs={b:dict(full=True,state='review',chunks=1) for b in sources}))
        wk=SimpleNamespace(D=self.root,UID=95452931,read=self.read,save=self.save)
        def validate(cards):
            result=subprocess.run(['node',str(SOURCE.parents[1]/'v38/gate38.mjs')],
                input=json.dumps(cards).encode(),capture_output=True,check=True,timeout=10)
            return json.loads(result.stdout)
        ex=SimpleNamespace(checked=lambda:None,validate=validate)
        spec=importlib.util.spec_from_file_location('coach_fixture',SOURCE.with_name('coach39.py'))
        coach=importlib.util.module_from_spec(spec)
        m=self.module
        with patch.dict(sys.modules,worker=wk,extract38=ex,ground39=SimpleNamespace(corroborate=None)):
            spec.loader.exec_module(coach)
            m.build=coach.build
            m.RejectedCoachCards=coach.RejectedCoachCards
            m.ingest=lambda *args:True
            m.extract38.build=lambda eligible:({},dict(audit=dict.fromkeys(eligible)))
            m.subprocess.run=lambda *a,**kw:subprocess.run(
                ['node',str(SOURCE.with_name('qa39.mjs'))],cwd=self.root,**kw)
            self.assertEqual(m.review(None),1)
        self.assertEqual(set(self.read('v39/published.json')['review']),{good['bv']})
        self.assertEqual(set(self.read('v39/review-retries.json')),{bad['bv']})
        self.assertEqual({x['bv'] for x in self.read('verified35.json').values()},{good['bv']})

    def test_generation_unknown_or_existing_source_aborts_whole_batch(self):
        for fault in ('dependency','existing','unknown'):
            with self.subTest(fault=fault):
                self.setup_batch()
                self.save('v39/review-retries.json',{})
                self.save('verified35.json',{'old':dict(bv=self.bad if fault=='existing' else 'other')})
                before=self.snapshot()
                def fail(*a,**kw):
                    if fault=='dependency':raise FileNotFoundError('gate')
                    owner='unknown' if fault=='unknown' else self.bad
                    raise self.module.RejectedCoachCards({owner:{'profile'}})
                self.module.build=fail
                self.assertEqual(self.module.review(None),0)
                self.assertEqual(self.snapshot(),before)
                self.assertEqual(set(self.read('v39/review-retries.json')),{self.good,self.bad})

    def test_generation_overlength(self):self.generation_batch('length')
    def test_generation_missing_anchor(self):self.generation_batch('anchor')
    def test_generation_gate_rejection(self):self.generation_batch('gate')

    def test_gate_bootstrap_and_prior_answer_regression(self):
        self.setup_batch()
        self.save('linked35.json',{})
        self.save('verified35.json',{})
        self.module.build({},eligible={self.good})
        def check():
            return subprocess.run(['node',str(SOURCE.with_name('qa39.mjs'))],cwd=self.root,
                                  capture_output=True,encoding='utf8',timeout=10)
        candidate=self.read('v39/candidate.json')
        candidate.pop('old')
        self.save('v39/candidate.json',candidate)
        first=check()
        self.assertEqual(first.returncode,0,first.stdout+first.stderr)
        self.assertIn('questions 1 ',first.stdout)
        self.save('verified35.json',candidate)
        self.save('v39/candidate.json',{})
        self.assertNotEqual(check().returncode,0)
        candidate[self.good]['tip']='盾三慧特把飞盾留在怪群中反弹飞弹。'
        self.save('v39/candidate.json',candidate)
        self.assertNotEqual(check().returncode,0)
        self.save('verified35.json',{})
        self.assertNotEqual(check().returncode,0)

    def test_unattributed_failures_leave_snapshot_intact(self):
        for code,payload in [(1,b''),(42,b'{'),(42,b'["missing"]'),(42,b'["old"]')]:
            with self.subTest(code=code,payload=payload):
                self.setup_batch()
                self.save('v39/review-retries.json',{})
                self.module.subprocess.run=lambda *a,**kw:SimpleNamespace(returncode=code,stdout=payload)
                self.assertEqual(self.module.review(None),0)
                self.assertEqual(len(self.builds),1)
                self.assertEqual(self.snapshot(),self.original)
                self.assertEqual(set(self.read('v39/review-retries.json')),{self.bad,self.good})

    def test_busy_before_rebuild_keeps_good_video_due(self):
        self.setup_batch()
        def run(*args,**kw):
            self.module.busy=lambda:True
            return SimpleNamespace(returncode=42,stdout=json.dumps([self.bad]).encode())
        self.module.subprocess.run=run
        self.assertEqual(self.module.review(None),0)
        self.assertEqual(self.snapshot(),self.original)
        self.assertEqual(set(self.read('v39/review-retries.json')),{self.bad})
        self.module.busy=lambda:False
        self.module.subprocess.run=lambda *args,**kw:SimpleNamespace(returncode=0)
        self.assertEqual(self.module.review(None),1)
        self.assertEqual(self.builds[-1],{'old',self.good})

    def test_rebuilt_batch_still_requires_successful_qa(self):
        self.setup_batch()
        results=iter([SimpleNamespace(returncode=42,stdout=json.dumps([self.bad]).encode()),
                      SimpleNamespace(returncode=1)])
        self.module.subprocess.run=lambda *a,**kw:next(results)
        self.assertEqual(self.module.review(None),0)
        self.assertEqual(len(self.builds),2)
        self.assertEqual(self.snapshot(),self.original)
        delays=self.read('v39/review-retries.json')
        self.assertEqual(delays[self.bad]['reason'],'publish:RejectedAlternatives')
        self.assertEqual(delays[self.good]['reason'],'publish:ValueError')

    def test_mechanic_hold_requires_exact_backup_and_commits_atomically(self):
        m=self.module
        old=dict(self.cards.pop('old'),kind='mechanic',tip='旧机制',bv='BV0000000009')
        self.save('verified35.json',{'old':old})
        before=self.snapshot()
        entry=dict(needsReview=True,reason='missing_source',original=dict(old,tip='different'))
        m.extract38.build=lambda **kw:({},dict(audit={'bv':{}},mechanicReview={'old':entry}))
        with self.assertRaises(ValueError):m.publish({'bv'})
        self.assertEqual(self.snapshot(),before)
        entry['original']=old
        self.attempt=self.root/'v38/published.json'
        with self.assertRaises(OSError):m.publish({'bv'})
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.read('v39/answers.json')['cards'],{'old':old})
        m.publish({'bv'})
        self.assertEqual(self.read('v39/answers.json')['cards'],{})
        self.assertEqual(self.read('v38/published.json')['mechanicReview']['old'],entry)

    def test_historical_correction_still_requires_qa(self):
        old=dict(self.cards.pop('old'),kind='correction',bv='BV178ywB2ECN',weapon='盾3',game=1,
                 tip='严冬收割要求冷冻，剩余生命不高于百分之十。')
        self.save('verified35.json',{'old':old})
        self.save('linked35.json',{})
        self.save('v39/candidate.json',{})
        before=self.snapshot()
        entry=dict(issues={'冰寒之触':'missing_source'},needsReview=True,reason='missing_source',original=old)
        self.module.extract38.build=lambda **kw:({},dict(audit={'bv':{}},mechanicReview={'old':entry}))
        self.module.subprocess.run=lambda *a,**kw:subprocess.run(
            ['node',str(SOURCE.with_name('qa39.mjs'))],cwd=self.root,**kw)
        with self.assertRaisesRegex(ValueError,'answer gate'):self.module.publish({'bv'})
        self.assertEqual(self.snapshot(),before)

        report=self.dir/'mechanic-alerts.json'
        pending=self.read(report)
        self.assertEqual(pending['cards']['old']['issues'],{'冰寒之触':'missing_source'})
        self.assertIn('盾三严冬收割分段笔记',pending['questions'])
        self.assertNotIn(old['tip'],report.read_text('utf8'))
        self.cards['old']=old
        self.module=self.load()
        self.module.recover()
        self.assertEqual(self.read(report),pending)
        self.attempt=self.root/'v38/published.json'
        with self.assertRaises(OSError):self.module.publish({'bv'})
        self.assertEqual(self.read(report),pending)
        self.module.publish({'bv'})
        self.assertEqual(self.read(report)['cards'],{})
        self.assertEqual(self.read(report)['questions'],[])

    def test_alert_recovery_after_answer_commit(self):
        alert=self.dir/'mechanic-alerts.json'
        self.save(alert,dict(cards={'old':{}},questions=['old']))
        self.attempt=alert
        self.error=Crash
        with self.assertRaises(Crash):self.module.publish({'bv'})
        live=self.read(self.dir/'answers.json')
        self.assertTrue((self.dir/'publish.pending').exists())
        self.assertEqual(self.read(alert)['questions'],['old'])
        restarted=self.load()
        restarted.recover()
        restarted.recover()
        self.assertEqual(self.read(alert),dict(cards={},questions=[],resolvedGeneration=live['generation']))
        self.assertEqual(self.read(self.dir/'answers.json'),live)
        self.assertFalse((self.dir/'publish.pending').exists())

    def test_action_retirement_requires_matching_ledger_and_archive(self):
        old=dict(self.cards.pop('old'),mid=42,kind='action',bv='bv',weapon='盾3',game=1,page=1)
        self.save('verified35.json',{'old':old})
        before=self.snapshot()
        coverage=dict(weapon='盾3',game=1,pages=1,chunks=2)
        entry=dict(reason='unsupported_sequence',needsReview=True,original=old,coverage=coverage)
        audit={'bv':dict(actionCoverage=coverage,segments=2)}
        self.module.extract38.build=lambda **kw:({},dict(audit=audit,actionReview={'old':entry}))
        self.save('progress.json',dict(jobs={'bv':dict(full=True,pages=1,chunks=3)}))
        with self.assertRaises(ValueError):self.module.publish({'bv'})
        self.assertEqual(self.snapshot(),before)
        self.save('progress.json',dict(jobs={'bv':dict(full=True,pages=1,chunks=2)}))
        entry['original']=dict(old,page=2)
        with self.assertRaises(ValueError):self.module.publish({'bv'})
        self.assertEqual(self.snapshot(),before)
        entry['original']=old
        self.module.publish({'bv'})
        self.assertEqual(self.read('v39/answers.json')['cards'],{})
        self.assertEqual(self.read('v38/published.json')['actionReview']['old'],entry)

    def test_interrupted_write_rolls_back(self):
        for dest in self.paths[1:]:
            with self.subTest(dest=dest):
                self.attempt=self.root/dest
                with self.assertRaises(OSError):self.module.publish({'bv'})
                self.assertEqual(self.snapshot(),self.original)

    def test_restart_before_commit(self):
        self.error=Crash
        self.attempt=self.root/'v38/published.json'
        with self.assertRaises(Crash):self.module.publish({'bv'})
        module=self.load()
        self.assertFalse(module.waiting({}))
        self.assertEqual(self.snapshot(),self.original)

    def test_crash_after_commit_before_cleanup(self):
        orig=self.module.recover
        def crash_on_cleanup():
            if (self.dir/'publish.pending').exists():raise Crash()
            orig()
        self.module.recover=crash_on_cleanup
        with self.assertRaises(Crash):self.module.publish({'bv'})
        before=self.snapshot()
        self.load().waiting({})
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.read('v39/answers.json')['short'],self.short)
        self.assertFalse((self.dir/'publish.pending').exists())

    def test_last_write_failure_preserves_previous_generation(self):
        self.module.publish({'bv'})
        before=self.snapshot()
        active=self.read('v39/answers.json')
        self.cards['new']=dict(verified=True,version=38,refs=['more'])
        self.attempt=self.dir/'answers.json'
        with self.assertRaises(OSError):self.module.publish({'bv'})
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.read('v39/answers.json'),active)

    def test_committed_data_survives_restart(self):
        self.module.publish({'bv'})
        self.assertEqual(self.read('approved.json'),self.short)
        self.assertEqual(self.read('verified35.json'),self.cards)
        self.assertEqual(self.read('v39/answers.json')['cards'],self.cards)
        self.assertEqual(self.read('v39/answers.json')['short'],self.short)
        before=self.snapshot()
        self.load().waiting({})
        self.assertEqual(self.snapshot(),before)

    def test_busy_startup_recovers_before_yield(self):
        self.error=Crash
        self.attempt=self.root/'v38/published.json'
        with self.assertRaises(Crash):self.module.publish({'bv'})
        self.assertNotEqual(self.snapshot(),self.original)
        spec=importlib.util.spec_from_file_location('loop_fixture',SOURCE.with_name('continuous39.py'))
        daemon=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,dict(worker=SimpleNamespace(save=self.save,busy=lambda:True),
                pipeline37=SimpleNamespace(),review39=self.load(),msvcrt=SimpleNamespace())):
            spec.loader.exec_module(daemon)
        daemon.time=SimpleNamespace(time=lambda:0,sleep=lambda _: (_ for _ in ()).throw(Crash()))
        daemon.Path=lambda name:self.root/name
        with self.assertRaises(Crash):daemon.loop()
        self.assertEqual(self.read('heartbeat.json')['mode'],'yield')
        self.assertEqual(self.snapshot(),self.original)

    def query_node(self):
        # Actual reader in a fresh Node process, independent of Python mocks.
        mod=(SOURCE.parents[2]/'src/v32-video.js').as_uri()
        code="""
          import {pathToFileURL} from 'node:url';
          const {videoReader,learnedVideo}=await import(process.argv[1]);
          const dir=pathToFileURL(process.cwd()+'/');
          const get=videoReader(dir);
          const lesson=learnedVideo('盾三最新打法',1,dir,get);
          console.log(JSON.stringify([get('verified35.json').old.tip,lesson?.answer]));
        """
        raw=subprocess.check_output(['node','--input-type=module','-e',code,mod],cwd=self.root)
        return json.loads(raw)

    def test_python_to_node_before_during_and_after_failure(self):
        old='先练飞盾压住目标再调整站位'
        new='敌人离开盾圈后再从侧面召回'
        record=dict(mid=95452931,game=1,weapon='盾3',tip=old,bv='BV1234567890',date=1)
        self.save('verified35.json',{'old':dict(tip=old)})
        self.save('approved.json',{'sample':record})
        self.cards['old']['tip']=new
        self.short={'sample':dict(record,tip=new)}
        def check(expected):
            tip,reply=self.query_node()
            self.assertEqual(tip,expected)
            self.assertIn(expected,reply)
        check(old)
        self.error=Crash
        self.attempt=self.root/'approved.json'
        with self.assertRaises(Crash):self.module.publish({'bv'})
        self.assertEqual(self.read('verified35.json')['old']['tip'],new)
        check(old)
        self.module=self.load()
        self.module.waiting({})
        check(old)
        self.module.publish({'bv'})
        check(new)

    def test_interrupted_recovery_accepts_already_restored_backup(self):
        self.error=Crash
        self.attempt=self.root/'v38/published.json'
        with self.assertRaises(Crash):self.module.publish({'bv'})
        (self.dir/'rollback-0.bak').replace(self.root/'verified35.json')
        self.load().recover()
        self.assertEqual(self.snapshot(),self.original)
        self.assertFalse((self.dir/'publish.pending').exists())

    def test_corrupt_backup_preserves_journal_and_active_generation(self):
        self.error=Crash
        self.attempt=self.root/'v38/published.json'
        with self.assertRaises(Crash):self.module.publish({'bv'})
        before=self.snapshot()
        old=self.dir/'rollback-1.bak'
        old.write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError,'unverifiable'):self.load().recover()
        self.assertEqual(self.snapshot(),before)
        self.assertTrue((self.dir/'publish.pending').exists())
        self.assertEqual(self.read('v39/answers.json')['cards'],{'old':1})
        old.write_bytes(self.original[1])
        self.load().recover()
        self.assertEqual(self.snapshot(),self.original)

    def test_manual_publish_cannot_bypass_worker_lock(self):
        def denied(*args):raise OSError('in use')
        with patch.dict(sys.modules,dict(msvcrt=SimpleNamespace(locking=denied,LK_NBLCK=1))):
            with self.assertRaisesRegex(RuntimeError,'worker.lock'):self.module.publish_cli()
        self.assertEqual(self.snapshot(),self.original)
        self.assertFalse((self.dir/'answers.json').exists())

    def test_legacy_live_stage_refuses_v39_directory(self):
        spec=importlib.util.spec_from_file_location('legacy',SOURCE.parents[1]/'v38/strategy39.py')
        old=importlib.util.module_from_spec(spec)
        fake=SimpleNamespace(D=self.root,B=self.root,UID=42,read=self.read,save=self.save)
        with patch.dict(sys.modules,dict(worker=fake)):spec.loader.exec_module(old)
        with self.assertRaisesRegex(RuntimeError,'V3.9'):old.stage(live=True)
        self.assertEqual(self.snapshot(),self.original)

if __name__=='__main__':unittest.main()
