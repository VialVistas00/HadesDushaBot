"""Offline job scheduling with a simulated sharing violation."""
import ast
import contextlib
import datetime
import importlib.util
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SRC=Path(__file__).resolve().parents[1]/'state/v39'
A,B,C=['BV%010d'%i for i in range(3)]

class Queue(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.enterContext(contextlib.chdir(temp.name))
        self.clock=SimpleNamespace(time=lambda:1000,monotonic=lambda:100,sleep=self.stop)
        self.jobs={k:dict(state='queued',chunks=7) for k in (A,B,C)}
        self.state=dict(jobs=self.jobs,day=dict(date='today',processed=0),scan='today',upgrade34=True)
        Path('progress.json').touch()
        self.calls=[]
        self.enterContext(patch.object(sys,'argv',['offline']))
        self.enterContext(patch.object(sys,'path',[str(SRC.parent/'v38'),*sys.path]))
        import repair38
        self.worker=w=SimpleNamespace(time=self.clock,dt=datetime,Path=Path,re=re,sys=sys,B=Path('.'),
            SourceRejected=getattr(repair38,'SourceRejected',PermissionError),
            read=lambda p:self.state if p=='progress.json' else [],today=lambda:'today',
            busy=lambda:False,report=lambda s,**kw:None,local=contextlib.nullcontext,learn=self.learn)
        tree=ast.parse((SRC/'learning39.py').read_text('utf8'))
        tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in ('main','roll_day','select_targets','job_error','job_success')]
        exec(compile(tree,'worker','exec'),vars(w))
        spec=importlib.util.spec_from_file_location('daemon',SRC/'continuous39.py')
        self.d=d=importlib.util.module_from_spec(spec)
        review=SimpleNamespace(review=lambda *a:None,waiting=lambda jobs:False,recover=lambda:None)
        with patch.dict(sys.modules,worker=w,review39=review,pipeline37=SimpleNamespace(plan=lambda b:None),msvcrt=SimpleNamespace()):
            spec.loader.exec_module(d)
        d.time=self.clock
        d.night=[datetime.datetime.now().hour<7]
        d.pulse=d.report=lambda *_:None

    def stop(self,_):raise StopIteration

    def learn(self,b,j,*args):
        self.calls.append(b)
        if b==A and self.calls.count(A)==1:raise PermissionError(13,'sharing violation')
        if b==B:raise self.worker.SourceRejected()
        j['state']='review'

    def daemon(self):
        with self.assertRaises(StopIteration):self.d.loop()

    def check_queue(self,run,delay):
        run()
        self.assertEqual(self.calls,[A,B,C])
        self.assertEqual(self.jobs[A]['state'],'retry')
        self.assertEqual(self.jobs[A]['retryAfter'],1000+delay)
        self.assertEqual(self.jobs[B]['state'],'excluded')
        self.assertEqual(self.state['day']['processed'],1)
        self.clock.time=lambda:1000+delay
        run()
        self.assertEqual(self.calls,[A,B,C,A])
        self.assertEqual(self.jobs[A],dict(state='review',chunks=7))
        self.assertEqual(self.state['day']['processed'],2)

    def test_continuous(self):self.check_queue(self.daemon,300)
    def test_manual(self):self.check_queue(self.worker.main,3600)
    def test_persistent_lock_backoff(self):
        job=self.jobs[A]
        for attempt,(status,due) in enumerate([('retry',1300),('retry',1600),('failed',2200)],1):
            self.worker.job_error(job,PermissionError(13,'locked'),300)
            self.assertEqual((job['state'],job['retryAfter'],job['tries']),(status,due,attempt))
            self.assertEqual(job['chunks'],7)

    def test_interrupt_preserves_progress(self):
        def interrupt(*args):raise InterruptedError()
        self.worker.learn=interrupt
        self.worker.main()
        self.assertEqual(self.jobs[A],dict(state='queued',chunks=7))
        self.assertEqual(self.state['day']['processed'],0)
    def invalid_only(self,run):
        import json
        self.jobs.clear()
        self.jobs['bad']=dict(state='working',chunks=8)
        self.jobs['BV0000000001/']=dict(state='retry',retryAfter=5000)
        self.jobs['legacy']=dict(state='verified')
        path=Path('progress.json')
        def persist(s):path.write_text(json.dumps(s),'utf8')
        self.d.report=persist
        self.worker.report=lambda s,**kw:persist(s) if not kw.get('refresh') else None
        starts=[]
        self.worker.local=lambda:contextlib.nullcontext(starts.append(True))
        run()
        saved=json.loads(path.read_text('utf8'))['jobs']
        self.assertEqual(saved['bad'],dict(state='excluded',reason='InvalidBV',chunks=8))
        self.assertEqual(saved['BV0000000001/']['state'],'excluded')
        self.assertEqual(saved['legacy'],dict(state='verified'))
        self.state['jobs']=saved
        run()
        self.assertEqual(self.calls,[])
        self.assertEqual(starts,[])

    def test_invalid_manual(self):self.invalid_only(self.worker.main)
    def test_invalid_continuous(self):self.invalid_only(self.daemon)

    def test_skip_invalid_prefetch(self):
        self.jobs.clear()
        for key in (C,'bad',A):self.jobs[key]=dict(state='queued')
        plans=[]
        self.d.pipeline.plan=plans.append
        self.daemon()
        self.assertEqual(plans,[A,None])
        self.assertEqual(self.calls,[C,A])
        self.assertEqual(self.jobs['bad']['state'],'excluded')
    def test_review_can_run_without_valid_video(self):
        self.jobs.clear()
        self.jobs['bad']=dict(state='queued')
        waiting=[True,False]
        self.d.review_waiting=lambda jobs:waiting.pop(0)
        reviews=[]
        self.d.review=lambda ask,n:reviews.append(n)
        self.daemon()
        self.assertEqual(reviews,[2])
        self.assertEqual(self.calls,[])

    def test_first_json_retry_only_continuous(self):
        for index,job in enumerate(self.jobs.values(),1):
            job.update(state='retry',retryAfter=1100,tries=index,reason='JSONDecodeError')
        self.assertEqual(self.worker.select_targets(self.jobs),([],False))
        self.assertEqual(self.worker.select_targets(self.jobs,True),([(A,self.jobs[A])],False))
    def test_report_mechanic_counts(self):
        import json
        tree=ast.parse((SRC/'learning39.py').read_text('utf8'))
        tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in
                   ('report','roll_day','mechanic_counts','read','save','today')]
        env=dict(_mechanic_cache={},Path=Path,D=Path.cwd(),json=json,dt=datetime,UID=42,print=lambda *a,**kw:None)
        exec(compile(tree,'offline','exec'),env)
        for folder in ('v38','v39'):Path(folder).mkdir()
        def report():
            with patch.dict(sys.modules,review39=SimpleNamespace(review_counts=lambda jobs:dict(due=len(jobs)))):
                env['report'](self.state)
            data=env['read']('status.json')
            self.assertEqual(data['reviewQueue'],dict(due=3))
            self.assertNotIn('private',str(data))
            self.assertEqual(env['read']('progress.json'),self.state)
            return data['mechanics']
        self.assertEqual(report(),dict(blocked=0,archived=0))
        env['save']('v39/mechanic-alerts.json',dict(cards={'private':{},'b':{}},questions=['private']))
        env['save']('v38/published.json',dict(mechanicReview={
            'a':dict(needsReview=True,original='private'),'b':dict(needsReview=False)}))
        self.assertEqual(report(),dict(blocked=2,archived=1))
        with patch.dict(env,read=lambda p:self.fail('reread snapshot') if str(p).endswith('published.json') else json.loads(Path(p).read_text('utf8'))):
            self.assertEqual(report(),dict(blocked=2,archived=1))
        env['save']('v39/mechanic-alerts.json',dict(cards={}))
        self.assertEqual(report(),dict(blocked=0,archived=1))
        Path('v38/published.json').write_bytes(b'{')
        self.assertEqual(report(),dict(blocked=0,archived=None))
        env['save']('v38/published.json',{})
        self.assertEqual(report(),dict(blocked=0,archived=0))

    def test_midnight_during_scan_backoff_persists_once(self):
        self.jobs.clear()
        self.state.update(scan='old',day=dict(date='today',new=5,processed=8))
        self.worker.discover=lambda:[]
        self.now=1000
        self.clock.time=lambda:self.now
        self.worker.today=lambda:'today' if self.now<1060 else 'tomorrow'
        reports=[]
        self.d.report=lambda s:reports.append(s['day'].copy())
        self.worker.local=lambda:self.fail('idle model')
        def advance(seconds):
            self.now+=seconds
            if self.now>=1300:raise StopIteration
        self.clock.sleep=advance
        self.daemon()
        self.assertEqual(reports,[dict(date='today',new=5,processed=8),dict(date='tomorrow',new=0,processed=0)])

    def test_refresh_before_model_and_idle_no_write(self):
        import json
        self.jobs.clear()
        self.state['day'].update(new=0)
        self.now=1000
        self.clock.time=lambda:self.now
        self.finished=False
        def counts(jobs):
            due=not self.finished and self.now>=1120
            return dict(due=int(due),reviewRetry=0,publishRetry=int(not self.finished and not due))
        self.d.review_waiting=lambda jobs:counts(jobs)['due']>0
        self.d.review=lambda *a:setattr(self,'finished',True)
        tree=ast.parse((SRC/'learning39.py').read_text('utf8'))
        tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in ('report','roll_day','read','save')]
        env=dict(Path=Path,json=json,dt=datetime,UID=42,today=self.worker.today,
                 mechanic_counts=lambda:{},print=lambda *a,**kw:None)
        exec(compile(tree,'offline','exec'),env)
        writes=[]
        save=env['save']
        def track(p,data):
            writes.append(str(p))
            save(p,data)
        env['save']=self.worker.save=track
        self.worker.report=env['report']
        self.worker.read=env['read']
        save('progress.json',self.state)
        self.enterContext(patch.dict(sys.modules,review39=SimpleNamespace(review_counts=counts)))
        starts=[]
        def start():
            starts.append((self.now,env['read']('status.json')['reviewQueue']['due']))
            return contextlib.nullcontext()
        self.worker.local=start
        def advance(seconds):
            self.now+=seconds
            if self.now>=1300:raise StopIteration
        self.clock.sleep=advance
        self.daemon()
        self.assertEqual(starts,[(1120,1)])
        self.assertEqual(writes.count('progress.json'),0)
        self.assertEqual(writes.count('status.json'),3)
        self.assertEqual(env['read']('status.json')['reviewQueue'],counts({}))
        self.assertEqual(env['read']('status.json')['mode'],'continuous')
    def test_midnight_checkpoint_and_completion(self):
        import json
        self.jobs.clear()
        self.jobs[A]=dict(state='queued',original='verified')
        self.state['day'].update(new=2,processed=9)
        w=self.worker
        self.date='today'
        w.today=lambda:self.date
        w.discover=lambda:[]
        tree=ast.parse((SRC/'learning39.py').read_text('utf8'))
        tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in
                   ('learn','report','roll_day','read','save')]
        w.json=json
        w.UID=42
        w.mechanic_counts=lambda:{}
        w.print=lambda *a,**kw:None
        exec(compile(tree,'offline','exec'),vars(w))
        w.save('progress.json',self.state)
        self.d.report=lambda s:w.report(s,mode='continuous')
        def process(b,ask,j,busy,checkpoint,deadline):
            self.date='tomorrow'
            j['chunks']=8
            checkpoint()
            self.during=w.read('status.json')
            return dict(mid=42,bv=b,times=[0],observed=['test'])
        with patch.dict(sys.modules,studyfull=SimpleNamespace(process=process),
                        review39=SimpleNamespace(review_counts=lambda jobs:{})):
            self.daemon()
        self.assertEqual(self.during['mode'],'continuous')
        self.assertEqual(self.during['day'],dict(date='tomorrow',new=0,processed=0))
        self.assertEqual(w.read('today.json')['day']['processed'],9)
        self.assertEqual(w.read('tomorrow.json')['day']['processed'],1)
        self.assertEqual(w.read('progress.json')['jobs'][A]['chunks'],8)

    def test_scan_finishes_next_day(self):
        self.jobs.clear()
        self.state.update(scan='old',day=dict(date='today',processed=9,new=2))
        def scan():
            self.worker.today=lambda:'tomorrow'
            return [dict(bvid=C)]
        self.worker.discover=scan
        self.daemon()
        self.assertEqual(self.state['scan'],'tomorrow')
        self.assertEqual(self.state['day'],dict(date='tomorrow',new=1,processed=1))

    def test_qq_busy_on_model_start(self):
        reviews=[]
        plans=[]
        self.d.review=lambda *a:reviews.append(True)
        self.d.pipeline.plan=plans.append
        def start():
            self.worker.busy=lambda:True
            return contextlib.nullcontext()
        self.worker.local=start
        self.daemon()
        self.assertEqual((reviews,plans,self.calls),([],[],[]))
    def test_midnight_after_last_checkpoint(self):
        for mode in ('manual','continuous'):
            with self.subTest(mode=mode):
                self.jobs.clear()
                self.jobs[A]=dict(state='queued',chunks=8)
                self.state.update(scan='today',day=dict(date='today',processed=9,new=2))
                self.worker.today=lambda:'today'
                self.worker.discover=lambda:[]
                def finish(b,j,*args):
                    self.worker.today=lambda:'tomorrow'
                    j['state']='review'
                self.worker.learn=finish
                if mode=='manual':self.worker.main()
                else:self.daemon()
                self.assertEqual(self.state['day'],dict(date='tomorrow',new=0,processed=1))
                self.assertEqual(self.jobs[A],dict(state='review',chunks=8))

    def test_stop_during_startup_closes_model(self):
        actions=[]
        @contextlib.contextmanager
        def start():
            Path('stop35').touch()
            try:yield None
            finally:actions.append('closed')
        self.worker.local=start
        self.d.review=lambda *args:actions.append('review')
        self.d.pipeline.plan=lambda b:actions.append('plan')
        self.d.loop()
        self.assertEqual(actions,['closed'])
        self.assertEqual(self.calls,[])
    def test_stop_between_segments_preserves_checkpoint_and_manual_mode(self):
        import json
        self.jobs.clear()
        self.jobs[A]=dict(state='queued',original='verified')
        w=self.worker
        w.json=json
        w.D=w.B=Path.cwd()
        w.UID=42
        w.continuous_mode=False
        tree=ast.parse((SRC/'learning39.py').read_text('utf8'))
        tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in
                   ('learn','read','save','busy')]
        exec(compile(tree,'offline','exec'),vars(w))
        Path('state/brain-v2').mkdir(parents=True)
        w.save('state/brain-v2/vision-status.json',dict(pending=0))
        w.save('progress.json',self.state)
        self.d.report=lambda s:w.save('progress.json',s)
        @contextlib.contextmanager
        def local():
            try:yield self.calls.append
            finally:self.calls.append('closed')
        w.local=local
        def process(b,ask,j,busy,checkpoint,deadline):
            for i in range(j.get('chunks',0),3):
                if busy():raise InterruptedError()
                ask(i)
                j['chunks']=i+1
                checkpoint()
                if i==0:Path('stop35').touch()
            return dict(mid=42,bv=b,times=[0],observed=['test'])
        with patch.dict(sys.modules,studyfull=SimpleNamespace(process=process)):
            self.d.loop()
            self.assertEqual(self.calls,[0,'closed'])
            saved=w.read('progress.json')
            self.assertEqual(saved['jobs'][A],dict(state='queued',original='verified',chunks=1))
            self.assertEqual(saved['day']['processed'],0)
            self.assertFalse(w.busy())
            w.learn(A,saved['jobs'][A],self.calls.append,saved,999)
            self.assertEqual(self.calls,[0,'closed',1,2])
            self.assertEqual(saved['jobs'][A]['state'],'verified')
