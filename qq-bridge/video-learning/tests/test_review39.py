"""Offline review-queue integration tests. Never import a running worker."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / 'state/v39/review39.py'
IDS = ['BV%010d' % i for i in range(1, 5)]

class RejectedCoachCards(ValueError):
 def __init__(self,videos):
  super().__init__('rejected coach cards')
  self.videos=videos

class QueueTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.now = 1000
        self.attempts = []
        self.batches = []
        self.jobs = {b:dict(full=True,state='review',chunks=1) for b in IDS}
        self.save('progress.json',dict(jobs=self.jobs))
        self.save('published.json',dict(review={}))
        self.module = self.start()

    def read(self, path):
        return json.loads((self.root/path).read_text('utf8'))

    def save(self, path, value):
        (self.root/path).write_text(json.dumps(value),'utf8')

    def start(self):
        spec = importlib.util.spec_from_file_location('isolated_review',SOURCE)
        mod = importlib.util.module_from_spec(spec)
        worker = SimpleNamespace(D=self.root,B=self.root,read=self.read,save=self.save,UID=95452931,busy=lambda:False)
        blocked = lambda *a,**kw: self.fail('unexpected external call')
        with patch.dict(sys.modules, dict(worker=worker, extract38=SimpleNamespace(),
                mine39=SimpleNamespace(mine=blocked),media=SimpleNamespace(api=blocked),
                coach39=SimpleNamespace(O=self.root,build=blocked,sha=blocked,RejectedCoachCards=RejectedCoachCards))):
            spec.loader.exec_module(mod)
        mod.time = SimpleNamespace(time=lambda:self.now)
        def ingest(b,j,ask):
            self.attempts.append(b)
            if b==IDS[0]:raise ValueError('invalid local metadata')
            return True
        def publish(eligible=None):
            self.batches.append(eligible)
            self.save('published.json',{'review':dict.fromkeys(eligible or [])})
        mod.real_ingest=mod.ingest
        mod.ingest,mod.publish=ingest,publish
        return mod

    def test_review_status_tracks_scheduler_without_double_counting(self):
        done,fresh,waiting,blocked=IDS
        self.jobs[fresh]['state']='verified'
        self.jobs[waiting]['state']='accepted'
        self.jobs['bad']=dict(state='review',full=True)
        self.jobs['BV0000000005']=dict(state='review',full=False)
        self.jobs['BV0000000006']=dict(state='retry',full=True)
        self.save('published.json',dict(review={done:{}}))
        delay=dict(after=self.now+60,tries=1,reason='not_eligible')
        self.save('review-retries.json',{done:delay,waiting:delay,blocked:dict(delay,reason='publish:ValueError')})
        for seconds,expected in [(0,(1,1,1)),(60,(3,0,0))]:
            self.now+=seconds
            stats=self.module.review_counts(self.jobs)
            self.assertEqual(stats,dict(due=expected[0],reviewRetry=expected[1],publishRetry=expected[2]))
            self.assertEqual(stats['due'],len(self.module._pending(self.jobs)[0]))
        with patch.object(self.module,'read',side_effect=lambda path:self.fail('index reloaded') if path.name=='published.json' else self.read(path)):
            self.assertEqual(self.module.review_counts(self.jobs)['due'],3)
        self.save('published.json',dict(review={done:{},fresh:{}}))
        self.assertEqual(self.module.review_counts(self.jobs)['due'],2)
        self.save('published.json',dict(review='invalid'))
        self.assertIsNone(self.module.review_counts(self.jobs))
        (self.root/'published.json').write_bytes(b'{')
        self.assertIsNone(self.module.review_counts(self.jobs))

    def test_bad_first_job_limit_restart_and_retry(self):
        self.assertEqual(self.module.review(None,2),1)
        self.assertEqual(self.attempts,IDS[:2])
        self.assertEqual(self.batches,[{IDS[1]}])
        self.module=self.start()
        self.assertEqual(self.module.review(None,2),2)
        self.assertEqual(self.attempts,IDS)
        self.assertEqual(self.batches[-1],set(IDS[1:]))
        self.assertFalse(self.module.waiting(self.jobs))
        self.now+=300
        self.assertTrue(self.module.waiting(self.jobs))
        self.assertEqual(self.module.review(None),0)
        self.assertEqual(self.attempts,IDS+[IDS[0]])
        self.assertEqual(self.read('progress.json')['jobs'],self.jobs)

    def test_rejection_does_not_consume_or_publish(self):
        self.module.ingest=lambda *args:False
        self.assertEqual(self.module.review(None),0)
        self.assertEqual(self.batches,[])
        self.assertEqual(self.read('published.json')['review'],{})

    def test_qos_pause_does_not_consume_attempt(self):
        def pause(*args):raise InterruptedError()
        self.module.ingest=pause
        self.assertEqual(self.module.review(None),0)
        self.assertTrue(self.module.waiting(self.jobs))
        self.assertEqual(self.batches,[])

    def test_failed_batch_has_a_persistent_cooldown(self):
        self.module.ingest=lambda *args:True
        def fail(*args):raise ValueError('gate')
        self.module.publish=fail
        self.assertEqual(self.module.review(None,4),0)
        self.assertEqual(self.read('published.json')['review'],{})
        self.module=self.start()
        self.assertFalse(self.module.waiting(self.jobs))
        self.now+=300
        self.assertTrue(self.module.waiting(self.jobs))

    def seed_cache(self,b,src,notes):
        digest=self.module.fingerprint
        item=dict(mid=95452931,bv=b,examined=len(notes),fields={},clips=[])
        item['evidenceDigest']=digest(digest('six-v4',src,notes),item)
        self.save(b+'.six',item)
        self.save(b+'.proposal',dict(needsReview=True,proposal=None,evidenceDigest=digest('proposal-v12',item,None)))
        self.save(b+'.notes',notes)

    def test_cached_source_mismatch_isolated_before_publish(self):
        (self.root/'src').mkdir()
        self.save('src/v32-lessons.json',[])
        self.save('sources.json',{b:dict(mid=95452931,bv=b,segments=1,title='test',desc='') for b in IDS})
        for b in IDS:
            self.save(b+'.full-note',dict(mid=95452931,bv=b))
            self.seed_cache(b,self.read('sources.json')[b],[[1,0,{}]])
        self.save(IDS[0]+'.full-note',dict(mid=99,bv=IDS[0]))
        self.save(IDS[2]+'.six',dict(mid=95452931,bv=IDS[2],examined=3))
        self.module.ingest=self.module.real_ingest
        self.module.extract38.pieces=lambda bv,j:iter([(1,0,{})])
        self.assertEqual(self.module.review(None,4),2)
        self.assertEqual(self.batches,[{IDS[1],IDS[3]}])
        self.assertEqual(set(self.read('review-retries.json')),{IDS[0],IDS[2]})

    def test_invalid_completed_id_does_not_wake_review(self):
        self.assertFalse(self.module.waiting({'bad':dict(full=True,state='verified')}))

    def test_cached_evidence_checked_before_inference(self):
        b=IDS[0]
        (self.root/'src').mkdir()
        self.save('src/v32-lessons.json',[dict(bv=b,mid=95452931)])
        src=dict(bv=b,mid=95452931,segments=1,title='test',desc='')
        rows=[(1,0,dict(tip='current'))]
        self.module.extract38.pieces=lambda *args:iter(rows)
        calls=[]
        self.module.mine=lambda *a:calls.append('mine')
        ground=SimpleNamespace(propose=lambda *a:calls.append('proposal'))
        with patch.dict(sys.modules,ground39=ground):
            for source,notes in [(dict(src,segments=2),rows),(dict(src,mid=1),rows)]:
                self.save('sources.json',{b:source})
                self.save(b+'.notes',notes)
                self.assertFalse(self.module.real_ingest(b,self.jobs[b],None))
            self.save('sources.json',{b:src})
            self.save(b+'.notes',rows)
            self.save(b+'.six',dict(mid=95452931,bv=IDS[1],examined=1))
            self.assertFalse(self.module.real_ingest(b,self.jobs[b],None))
            self.assertEqual(calls,[])
            self.seed_cache(b,src,rows)
            self.save(b+'.proposal',dict(needsReview=True,proposal='stale'))
            self.assertTrue(self.module.real_ingest(b,self.jobs[b],None))
            self.assertEqual(calls,['proposal'])

    def test_clip_positions_are_page_specific_and_not_pickup_times(self):
        wk=SimpleNamespace(D=self.root,UID=95452931,read=self.read,save=self.save,busy=None,local=None)
        spec=importlib.util.spec_from_file_location('miner',SOURCE.parent/'mine39.py')
        miner=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,worker=wk,psutil=SimpleNamespace()):
            spec.loader.exec_module(miner)
        rows=[(1,0,dict(times=[4,9,14,20,25,30],ocr={'14':'先冲刺再接普攻','9':'先冲刺再接普攻'},
                        signals=['先走位再用特攻','先蓄力再接横扫'],signalWindow=[0,30],signalPositions=[['speech',12],['subtitle',6.5]])),
              (2,0,dict(ocr={'9':'先换弹再接普攻'},times=[9])),
              (2,60,dict(signals=['先架盾再接冲刺']))]
        clips=miner.compact(rows)
        self.assertIn([1,9,'先冲刺再接普攻','ocr'],clips)
        self.assertIn([2,9,'先换弹再接普攻','ocr'],clips)
        self.assertIn([1,12,'先走位再用特攻','speech'],clips)
        self.assertIn([1,6.5,'先蓄力再接横扫','subtitle'],clips)
        self.assertIn([2,60,'先架盾再接冲刺','segment'],clips)
        self.assertNotIn(14,[clip[1] for clip in clips])
        for position in [['speech',91],['speech',-1],['subtitle',32],['speech',True],['speech','bad']]:
            note=dict(signals=['先走位再用特攻'],signalWindow=[30,60],signalPositions=[position])
            self.assertEqual(miner.compact([(2,30,note)]),[[2,30,'先走位再用特攻','segment']])
        self.assertEqual(miner.compact([(1,0,dict(times=[3],ocr={'99':'先走位再用特攻'}))]),[])


        for phrase in ['怪物先蓄力再横扫玩家','首领先冲刺再普攻玩家随后架盾','怪物自己先冲刺再普攻','敌方角色蓄力再横扫','敌人被玩家击退后先冲刺再普攻',
                       '玩家被敌人冲刺再普攻命中','敌人先蓄力再横扫，随后冲刺再普攻',
                       '首领朝玩家先冲刺再普攻','敌人先冲刺再普攻，自己随后架盾再收盾']:
            with self.subTest(phrase=phrase):
                self.assertEqual(miner.compact([(1,0,dict(scene=phrase))]),[])
        for phrase,expected in [
          ('敌人先蓄力再横扫，玩家架盾再收盾','玩家架盾再收盾'),
          ('玩家先冲刺再普攻，敌方角色蓄力再横扫','玩家先冲刺再普攻'),
          ('玩家对着敌人先冲刺再普攻','玩家对着敌人先冲刺再普攻'),
          ('如果有慧冲，玩家先冲刺再普攻','如果有慧冲，玩家先冲刺再普攻')]:
            with self.subTest(phrase=phrase):
                self.assertEqual(miner.compact([(1,0,dict(scene=phrase))]),[[1,0,expected,'segment']])

        prompts=[]
        def ask(prompt):
            prompts.append(prompt)
            return {}
        result=miner.mine(dict(mid=wk.UID,bv=IDS[0],title='盾三',desc=''),ask,
                          [(1,0,dict(scene='敌人先蓄力再横扫，玩家架盾再收盾'))])
        self.assertIn('玩家架盾再收盾',prompts[0])
        self.assertNotIn('蓄力再横扫',prompts[0])
        self.assertEqual(result['clips'],[[1,0,'玩家架盾再收盾','segment']])

    def test_questions_and_guesses_never_become_six_question_evidence(self):
        wk=SimpleNamespace(D=self.root,UID=95452931,read=self.read,save=self.save,busy=None,local=None)
        spec=importlib.util.spec_from_file_location('miner',SOURCE.parent/'mine39.py')
        miner=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,worker=wk,psutil=SimpleNamespace()):
            spec.loader.exec_module(miner)
        def clips(text):
            return [x[2] for x in miner.compact([(1,0,dict(signals=[text]))])]
        for text in ['先冲刺再普攻？','先冲刺再普攻?','能不能先冲刺再普攻','可以先冲刺再普攻吗',
                     '先冲刺再普攻行不行','先冲刺再普攻是不是更快','先冲刺再普攻有没有用',
                     '也许先冲刺再普攻','我猜先冲刺再普攻','好像先冲刺再普攻','可能要先冲刺再普攻',
                     '先冲刺再普攻大概可以吧','听说先冲刺再普攻','是否应该先冲刺再普攻',
                     '能 不 能 先冲刺再普攻','怎么先冲刺再普攻','问：先冲刺再普攻']:
            with self.subTest(text=text):self.assertEqual(clips(text),[])
        for text in ['先冲刺再普攻？先架盾再收盾。','能不能先冲刺再普攻?先架盾再收盾。',
                     '好像先冲刺再普攻；先架盾再收盾']:
            with self.subTest(text=text):self.assertEqual(clips(text),['先架盾再收盾'])
        for text in ['不建议先冲刺再普攻','没有慧冲就不要冲刺再普攻','如果有慧冲就先冲刺再普攻',
                     '先冲刺再普攻可能被打断','先冲刺再普攻会有风险']:
            with self.subTest(text=text):self.assertEqual(clips(text),[text])

        prompts=[]
        def ask(prompt):
            prompts.append(prompt)
            return {}
        notes=[(1,0,dict(times=[3,8],ocr={'3':'先冲刺再普攻？','8':'先架盾再收盾。'},
                         scene='听说先横扫再投弹',signals=['能不能先蓄力再特攻'],
                         points=['好像先冲刺再换弹']))]
        result=miner.mine(dict(mid=wk.UID,bv=IDS[0],title='盾三',desc=''),ask,notes)
        self.assertEqual(result['clips'],[[1,8,'先架盾再收盾','ocr']])
        self.assertIn('先架盾再收盾',prompts[0])
        for phrase in ('冲刺再普攻','横扫再投弹','蓄力再特攻','冲刺再换弹'):
            self.assertNotIn(phrase,prompts[0])

    def test_refresh_and_resume_proposal(self):
        b=IDS[0]
        (self.root/'src').mkdir()
        self.save('src/v32-lessons.json',[dict(bv=b,mid=95452931)])
        src=dict(bv=b,mid=95452931,segments=1,title='盾3',desc='先冲刺再普攻')
        self.save('sources.json',{b:src})
        self.save(b+'.notes',[[1,0,dict(tip='old')]])
        self.save(b+'.six',dict(bv=b,mid=95452931,examined=1,fields={}))
        self.save(b+'.proposal',dict(needsReview=True,proposal='old'))
        rows=[(1,0,dict(tip='先冲刺再普攻'))]
        self.module.extract38.pieces=lambda *args:iter(rows)
        calls=[]
        def ask(prompt):
            calls.append('mine')
            return {'怎么打':'先冲刺再普攻'}
        def propose(a,item,ask):
            calls.append('proposal')
            if len(calls)==2:raise InterruptedError()
            return item['fields']
        wk=SimpleNamespace(D=self.root.parent,UID=95452931,read=self.read,save=self.save,busy=None,local=None)
        spec=importlib.util.spec_from_file_location('miner',SOURCE.parent/'mine39.py')
        miner=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,worker=wk,psutil=SimpleNamespace(),ground39=SimpleNamespace(propose=propose)):
            spec.loader.exec_module(miner)
            miner.O=self.root
            self.module.mine=miner.mine
            def run():return self.module.real_ingest(b,self.jobs[b],ask)
            with self.assertRaises(InterruptedError):run()
            self.assertEqual(self.read(b+'.proposal')['proposal'],'old')
            self.assertTrue(run())
            self.assertTrue(run())
            self.assertEqual(calls,['mine','proposal','proposal'])
            self.assertEqual(self.read(b+'.proposal')['proposal']['怎么打'],'先冲刺再普攻')
            rows[0][2]['tip']='先走位再特攻'
            self.assertTrue(run())
            self.assertEqual(calls[3:],['mine','proposal'])
            altered=self.read(b+'.six')
            altered['fields']['怎么打']='stale'
            self.save(b+'.six',altered)
            self.assertTrue(run())
            self.assertEqual(calls[5:],['mine'])
            manual=dict(needsReview=False,proposal='manual')
            self.save(b+'.proposal',manual)
            rows[0][2]['tip']='changed'
            self.assertFalse(run())
            self.assertEqual(self.read(b+'.proposal'),manual)
            self.assertEqual(len(calls),6)
            self.assertEqual(self.read('published.json'),dict(review={}))

    def test_generated_alternatives_pass_node_gate(self):
        import subprocess
        src=SOURCE.parents[2]/'src'
        profiles=json.loads((src/'v310-profiles.json').read_text('utf-8-sig'))
        out=self.root/'v39'
        out.mkdir()
        sources={}
        for profile in profiles:
            b=profile['bv']
            a=sources.setdefault(b,dict(bv=b,mid=95452931,title='',desc='',segments=1))
            a['title']+=profile['anchor']
            self.save(out/(b+'.six'),dict(mid=a['mid'],bv=b,examined=1,fields={}))
        self.save('progress.json',dict(jobs={b:dict(full=True,chunks=1) for b in sources}))
        self.save('profiles39.json',profiles)
        self.save('approved.json',{})
        self.save(out/'sources.json',sources)
        spec=importlib.util.spec_from_file_location('coach_fixture',SOURCE.parent/'coach39.py')
        mod=importlib.util.module_from_spec(spec)
        wk=SimpleNamespace(D=self.root,UID=95452931,read=self.read,save=self.save)
        with patch.dict(sys.modules,worker=wk,extract38=SimpleNamespace(checked=lambda:None,validate=lambda rows:[]),
                        ground39=SimpleNamespace(corroborate=None)):
            spec.loader.exec_module(mod)
            cards,_=mod.build({})
        alt={r['topic']:r for r in cards.values() if r['kind']=='coach-alternative'}
        self.assertEqual(len(alt),len(profiles))
        code="""import {rejectedCards} from '%s';
        import fs from 'node:fs';
        console.log(JSON.stringify(rejectedCards(JSON.parse(fs.readFileSync(0,'utf8')))))"""%(src/'v38-card-gate.js').as_uri()
        result=subprocess.run(['node','--input-type=module','-e',code],input=json.dumps(alt),
                              capture_output=True,encoding='utf8',check=True,timeout=15)
        self.assertEqual(json.loads(result.stdout),[])
        facts="""import {segment} from '%s';
        import fs from 'node:fs';
        import assert from 'node:assert/strict';
        const rows=Object.values(JSON.parse(fs.readFileSync(0,'utf8')));
        for(const [topic,item,expected] of [
          ['盾三慧特','神圣冲刺','第三层才补慧冲'],
          ['盾三慧特','雅典娜之援','慧大'],
          ['盾三慧特','混沌乱舞','没拿混沌乱舞'],
          ['盾三战特','灭顶之灾','没出灭顶之灾'],
          ['盾三战特','不可终日','配不可终日'],
          ['盾三雷特','爆裂回旋','无爆裂回旋通关'],
          ['剑一极速','静电释放','第一层拿'],
          ['矛二冰普','延展锐矛','改拿延展锐矛'],
          ['盾四雷投','暴风骤雪','第一层拿到暴风骤雪'],
          ['盾四猎投','慧冲','前期'],
          ['盾四猎投','猎普','第三层才补猎普'],
          ['盾四战投','求援','没拿求援'],
          ['盾三海特海雷','浪如刀割','很早拿到'],
          ['盾三战特耳环','骷髅耳环','第三层'],
          ['盾三零镜','奇美拉肉干','终战前']
        ]){
          const result=segment(topic+'视频里拿到'+item+'了吗',1,rows);
          assert.ok(result?.answer.includes(expected),item);
          assert.ok(!/替代思路|练法|拿到灭顶之灾后/.test(result.answer));
        }
        for(const q of ['盾三海特视频里没出海雷吗','矛二冰普视频里拿到三重刺击了吗',
                         '矛二慧普视频里拿到致命还击了吗','盾三酒特视频里拿到烈酒入喉了吗',
                         '盾三海特视频里拿到浪刀了吗','盾三雷特视频里拿到静电释放了吗']){
          assert.equal(segment(q,1,rows),null,q);
        }
        """%(src/'v32-video.js').as_uri()
        subprocess.run(['node','--input-type=module','-e',facts],input=json.dumps(cards),
                       encoding='utf8',check=True,timeout=15)
        # Exercise the full benchmark with generated coach cards plus four
        # synthetic correction fixtures. No production worker or KB needed.
        self.save('linked35.json',{})
        self.save('verified35.json',{})
        for name,weapon,term in [('神圣盾卫','盾3','受伤'),('严冬收割','盾3','百分之十'),
                                 ('邀宠召祸','剑1','受伤'),('海底激流','剑1','求援')]:
            cards[name]=dict(alt['盾三慧特'],weapon=weapon,kind='correction',
                             tip=f'{name}的测试机制与{term}有关。')
        self.save(out/'candidate.json',cards)
        for flags in ([],['--strict']):
            qa=subprocess.run(['node',str(SOURCE.with_name('qa39.mjs')),*flags],cwd=self.root,
                              capture_output=True,encoding='utf8',timeout=15)
            self.assertEqual(qa.returncode,0,qa.stdout+qa.stderr)
            self.assertIn('questions 19 uncovered 0 failed 0',qa.stdout)


    def test_mechanic_refresh_and_quarantine(self):
        wk=SimpleNamespace(D=self.root,B=self.root,UID=95452931,read=self.read,save=self.save)
        spec=importlib.util.spec_from_file_location('mechanics',SOURCE.parents[1]/'v38/strategy39.py')
        ex=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,worker=wk,play39=SimpleNamespace(improve=lambda rows:None)):
            spec.loader.exec_module(ex)
            current=['zh:2','TraitData.lua:7']
            ex.checked=lambda:{1:{'闪电攻击':('攻击会引发闪电。',current,'ZeusWeaponTrait'),
                                  '神圣攻击':('现在有新效果。',current,'AthenaWeaponTrait')},2:{}}
            ex.validate=lambda rows:[]
            (self.root/'src').mkdir()
            self.save('src/v32-lessons.json',[])
            self.save('linked35.json',{})
            def card(name):
                tip='片段相关机制：'+name+'，攻击会引发闪电。不据此认定本局选取。'
                return ex.new_row(1,'剑1',IDS[1],1,30,tip,'mechanic',['zh:2','old:900'],'lesson')
            old={'move':card('闪电攻击'),'changed':card('神圣攻击'),'gone':card('狮鹫坚炮')}
            self.save('verified35.json',old)
            fresh,metrics=ex.build(eligible=set())
            self.assertEqual(self.read('verified35.json'),old)
            self.assertEqual(set(fresh),{'move'})
            self.assertEqual(fresh['move']['refs'],current)
            self.assertNotEqual(fresh['move']['source'],old['move']['source'])
            held=metrics['mechanicReview']
            self.assertEqual(set(held),{'changed','gone'})
            for key in held:self.assertEqual(held[key]['original'],old[key])
            self.save('verified35.json',fresh)
            self.save(ex.OUT/'published.json',metrics)
            again,report=ex.build(eligible=set())
            self.assertEqual(again,fresh)
            self.assertEqual(report['mechanicReview'],held)

    def test_compound_corrections_recheck_each_source(self):
        wk=SimpleNamespace(D=self.root,B=self.root,UID=95452931,read=self.read,save=self.save)
        spec=importlib.util.spec_from_file_location('corrections',SOURCE.parents[1]/'v38/strategy39.py')
        ex=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,worker=wk,play39=SimpleNamespace(improve=lambda rows:None)):
            spec.loader.exec_module(ex)
            (self.root/'src').mkdir()
            self.save('src/v32-lessons.json',[])
            self.save('linked35.json',{})
            terms={
                '严冬收割':('玩家造成伤害时对冷冻目标自动判定，剩余生命不高于百分之十才触发，多阶段敌人还须到最后阶段。',['threshold','trigger','translation'],'InstantChillKill'),
                '冰寒之触':('受到伤害后，会对敌人造成伤害，并将其彻底冷冻。',['ice'],'DemeterRetaliateTrait'),
                '无边神力':('求援后，提高你造成的所有伤害。持续时间15秒。',['call'],'OnWrathDamageBuffTrait'),
                '心碎攻击':('普通攻击更强，可以施加虚弱。',['attack'],'AphroditeWeaponTrait')}
            ex.checked=lambda:{1:terms,2:{}}
            ex.validate=lambda rows:[]
            self.save('verified35.json',{k:dict(bv=b,game=1,mid=95452931) for k,b in
                       [('chill','BV178ywB2ECN'),('call','BV1rJDjB3Eby')]})
            old,_=ex.build(eligible=set())
            self.save('verified35.json',old)
            terms['心碎攻击'][1][0]='new attack'
            terms['冰寒之触'][1][0]='new ice'
            fresh,_=ex.build(eligible=set())
            self.assertEqual(fresh['chill']['refs'],['threshold','trigger','translation','new ice'])
            self.assertEqual(fresh['call']['refs'],['call','new attack'])
            for key in old:
                self.assertEqual(fresh[key]['tip'],old[key]['tip'])
                self.assertNotEqual(fresh[key]['source'],old[key]['source'])
            original=terms['无边神力']
            terms['无边神力']=(*original[:2],'OtherTrait')
            active,report=ex.build(eligible=set())
            self.assertEqual(set(active),{'chill'})
            self.assertEqual(report['mechanicReview']['call']['original'],old['call'])
            self.assertEqual(report['mechanicReview']['call']['issues'],{'无边神力':'changed_id'})
            terms['无边神力']=original
            del terms['冰寒之触']
            terms['心碎攻击']=('现在不再施加虚弱。',['new attack'],'AphroditeWeaponTrait')
            active,report=ex.build(eligible=set())
            self.assertEqual(active,{})
            self.assertEqual(report['mechanicReview']['chill']['reason'],'missing_source')
            self.assertEqual(report['mechanicReview']['call']['reason'],'changed_effect')
            self.assertEqual(report['mechanicReview']['call']['issues'],{'心碎攻击':'changed_effect'})
            self.assertEqual(report['mechanicReview']['chill']['issues'],{'冰寒之触':'missing_source'})
            self.assertEqual(self.read('verified35.json'),old)

    def test_direct_positions_in_generated_cards(self):
        import subprocess
        wk=SimpleNamespace(D=self.root,B=self.root,UID=95452931,read=self.read,save=self.save,busy=None,local=None)
        def load(name,path):
            spec=importlib.util.spec_from_file_location(name,path)
            mod=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        with patch.dict(sys.modules,worker=wk,psutil=SimpleNamespace(),
                        events38=SimpleNamespace(techniques=lambda *a:[],patterns=lambda *a:[]),
                        play39=SimpleNamespace(improve=lambda rows:None)):
            sys.modules['mine39']=load('mine39',SOURCE.parent/'mine39.py')
            ex=load('extract38',SOURCE.parents[1]/'v38/strategy39.py')
            ex.checked=lambda:{1:{name:('普通攻击会造成额外伤害。',['ref'],name)
                                for name in ['闪电攻击','心碎攻击','神圣攻击']},2:{}}
            ex.validate=lambda rows:[]
            (self.root/'src').mkdir()
            b=IDS[1]
            self.save('src/v32-lessons.json',[dict(mid=wk.UID,bv=b,tag='盾3',game=1)])
            for name in ['verified35','linked35']:self.save(name+'.json',{})
            row=dict(scene='冲刺再普攻，架盾再收盾',tip='闪电攻击',times=[62,68,75,82,89,94],
                     signals=['private闪电攻击，冲刺再普攻'],signalWindow=[60,100],signalPositions=[['speech',71.8]],
                     ocr={'75':'private心碎攻击','999':'private神圣攻击，架盾再收盾'})
            ex.pieces=lambda *a:iter([(2,60,row)])
            cards,metrics=ex.build(eligible={b})
            self.assertEqual(len(cards),3)
            self.assertNotIn('private',json.dumps([cards,metrics]))
            for item in cards.values():
                self.assertEqual(item['page'],2)
                expected=(75,'ocr') if '心碎攻击' in item['tip'] else (71,'speech')
                self.assertEqual((item['start'],item['positionKind']),expected)
            self.assertNotIn('神圣攻击',metrics['audit'][b]['topics'])
            code="""import {segment} from '%s';
            import fs from 'node:fs';
            const cards=Object.values(JSON.parse(fs.readFileSync(0,'utf8')));
            for(const card of cards)console.log(segment('盾三视频笔记',1,[card]).answer);
            """%(SOURCE.parents[2]/'src/v32-video.js').as_uri()
            result=subprocess.run(['node','--input-type=module','-e',code],input=json.dumps(cards),
                                  capture_output=True,encoding='utf8',check=True,timeout=10)
            self.assertNotIn('private',result.stdout)
            self.assertIn('语音提及',result.stdout)
            self.assertIn('画面文字',result.stdout)
            self.assertIn('P2 1:11',result.stdout)

            previous={key:dict(card,start=60,positionKind='segment') for key,card in cards.items()}
            foreign=next(k for k,c in previous.items() if c['kind']=='action')
            previous[foreign]['bv']=IDS[0]
            self.save('verified35.json',previous)
            refreshed,_=ex.build(eligible={b})
            self.assertEqual(refreshed[foreign],previous[foreign])
            for k in cards.keys()-{foreign}:self.assertEqual(refreshed[k],cards[k])
            self.assertEqual(self.read('verified35.json'),previous)

    def test_action_evidence_requires_local_order_and_positive_instruction(self):
        wk=SimpleNamespace(D=self.root,B=self.root,UID=95452931,read=self.read,save=self.save,busy=None,local=None)
        def load(name,path):
            spec=importlib.util.spec_from_file_location(name,path)
            mod=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        with patch.dict(sys.modules,worker=wk,psutil=SimpleNamespace(),
                        events38=SimpleNamespace(techniques=lambda *a:[],patterns=lambda *a:[]),
                        play39=SimpleNamespace(improve=lambda rows:None)):
            sys.modules['mine39']=load('mine39',SOURCE.parent/'mine39.py')
            ex=load('extract38',SOURCE.parents[1]/'v38/strategy39.py')
            ex.checked=lambda:{1:{},2:{}}
            ex.validate=lambda rows:[]
            (self.root/'src').mkdir()
            b=IDS[1]
            self.save('src/v32-lessons.json',[dict(mid=wk.UID,bv=b,tag='盾3',game=1)])
            for name in ['verified35','linked35']:self.save(name+'.json',{})
            def extract(scene,phrase='冲刺再普攻',tip='',points=None):
                row=dict(scene=scene,tip=tip,points=points or [],signals=[phrase])
                ex.pieces=lambda *a:iter([(1,0,row)])
                cards,_=ex.build(eligible={b})
                return [x['tip'].split('。')[0] for x in cards.values() if x['kind']=='action']
            for scene in ['冲刺离开。普攻打小怪','冲刺后架盾再普攻','不要冲刺再普攻',
                          '冲刺再普攻是错误示范','冲刺攻击后普攻','冲刺躲开。普攻再冲刺',
                          '看不清是否冲刺再普攻','敌人冲刺再普攻','冲刺再普攻？']:
                with self.subTest(scene=scene):self.assertEqual(extract(scene),[])
            self.assertEqual(extract('冲刺',tip='普攻'),[])
            for phrase in ['不推荐冲刺再普攻','冲刺再普攻很危险','能否冲刺再普攻','冲刺再普攻失败了']:
                with self.subTest(phrase=phrase):self.assertEqual(extract('冲刺再普攻',phrase),[])
            for scene,phrase in [('普攻清杂。冲刺再普攻','冲刺再普攻'),
                                 ('冲刺后立即接普通攻击','冲刺，随后普攻'),
                                 ('冲刺再普攻','不要贪刀。冲刺后接普攻')]:
                with self.subTest(scene=scene,phrase=phrase):
                    self.assertEqual(extract(scene,phrase),['片段练习：先冲刺，再接普攻'])
            self.assertEqual(extract('架盾再收盾再冲刺','架盾后收盾再冲刺'),
                             ['片段练习：先架盾，再接收盾','片段练习：先收盾，再接冲刺'])
            self.assertEqual(extract('冲刺再普攻',tip='冲刺后不接普攻'),[])
            self.assertEqual(extract('冲刺再普攻','冲刺再普攻。冲刺再普攻是错误示范。'),[])
            self.assertEqual(extract('冲刺再普攻','普攻再冲刺'),[])
            self.assertEqual(extract('冲刺再普攻','冲刺再换弹再普攻'),[])
            self.assertEqual(extract('冲刺再普攻','冲刺攻击后普攻'),[])
            self.assertEqual(extract('普攻然后特攻','普通攻击后接特殊攻击'),['片段练习：先普攻，再接特攻'])
            self.assertEqual(extract('冲刺再普攻','冲刺再普攻',points=['不要冲刺再普攻']),[])

            for actor in ('敌人','怪物','小怪','精英怪','首领','Boss','冥王','老爹','牛头人','忒修斯'):
                with self.subTest(actor=actor):
                    self.assertEqual(extract(actor+'先架盾再冲刺','架盾再冲刺'),[])
                    self.assertEqual(extract('架盾再冲刺',actor+'先架盾再冲刺'),[])
                    self.assertEqual(list(ex.action_pairs(actor+'先蓄力再横扫')),[])
            for condition in ('如果有慧冲就','只有拿到双刃才能','拿到神圣冲刺后','没出雷特就','等敌人收招再','血量低时'):
                with self.subTest(condition=condition):
                    self.assertEqual(extract(condition+'冲刺再普攻'),[])
                    self.assertEqual(extract('冲刺再普攻',condition+'冲刺再普攻'),[])
            for scene in ('敌人先冲刺再普攻，玩家架盾再冲刺',
                          '怪物冲过来，我先架盾再冲刺',
                          '玩家面对敌人先架盾再冲刺',
                          '玩家架盾再冲刺躲开首领的攻击'):
                with self.subTest(scene=scene):
                    self.assertEqual(extract(scene,'架盾再冲刺'),['片段练习：先架盾，再接冲刺'])
            self.assertEqual(extract('敌人先冲刺再普攻，玩家冲刺再普攻'),['片段练习：先冲刺，再接普攻'])
            self.assertEqual(extract('玩家先架盾再冲刺','拿到慧冲才可以架盾再冲刺'),[])

            for phrase in ('冲刺再普攻需要慧冲','冲刺再普攻仅限有双刃时','冲刺再普攻必须配合反弹',
                           '冲刺再普攻得先有祝福','冲刺再普攻只适合打小怪','冲刺再普攻会被打断'):
                with self.subTest(trailing=phrase):self.assertEqual(extract('冲刺再普攻',phrase),[])
            self.assertEqual(extract('冲刺再普攻','冲刺再普攻。没有慧冲就不要冲刺再普攻。'),[])
            self.assertEqual(extract('敌人对我先冲刺再普攻'),[])
            self.assertEqual(extract('首领先冲刺再普攻再特攻','普攻再特攻'),[])
            self.assertEqual(extract('我对着首领冲刺再普攻'),['片段练习：先冲刺，再接普攻'])
            self.assertEqual(extract('玩家冲刺再普攻，敌人架盾再冲刺','架盾再冲刺'),[])

            for scene in ['敌方角色先冲刺再普攻','怪物自己先冲刺再普攻','首领朝玩家先冲刺再普攻',
                          '敌人被玩家击退后冲刺再普攻','敌人先架盾，自己随后冲刺再普攻',
                          '玩家被敌人击退后冲刺再普攻']:
                with self.subTest(scene=scene):self.assertEqual(extract(scene),[])
            self.assertEqual(extract('玩家自己先冲刺再普攻'),['片段练习：先冲刺，再接普攻'])

            for phrase in ['好像冲刺再普攻','我猜冲刺再普攻','冲刺再普攻行不行','能不能冲刺再普攻',
                           '先冲刺再普攻吗','冲刺再普攻有风险','冲刺再普攻可能被打断']:
                with self.subTest(uncertain=phrase):
                    self.assertEqual(extract('冲刺再普攻',phrase),[])
                    self.assertEqual(extract(phrase),[])
            self.assertEqual(extract('冲刺再普攻','冲刺再普攻？可以，冲刺再普攻。'),['片段练习：先冲刺，再接普攻'])

            for sentence in ['切勿架盾再冲刺','勿用架盾再冲刺','不架盾再冲刺','不再架盾再冲刺',
                             '千万别架盾再冲刺','不能架盾再冲刺','不应先架盾再冲刺']:
                with self.subTest(prohibited=sentence):
                    self.assertEqual(extract(sentence,'架盾再冲刺'),[])
                    self.assertEqual(extract('架盾再冲刺',sentence),[])
            for sentence in ['不要先冲刺，而要架盾再收盾','切勿冲刺再普攻，应该架盾再收盾',
                             '不是冲刺再普攻，而是架盾再收盾','别冲刺再普攻，改为架盾再收盾']:
                with self.subTest(contrast=sentence):
                    self.assertEqual(extract(sentence,'架盾再收盾'),['片段练习：先架盾，再接收盾'])
                    self.assertEqual(extract('架盾再收盾',sentence),['片段练习：先架盾，再接收盾'])
                    self.assertEqual(extract('冲刺再普攻',sentence),[])
            for sentence in ['不要冲刺，而要避免架盾再收盾','如果没有慧冲，不要冲刺，而要架盾再收盾',
                             '首领不是先冲刺，而是架盾再收盾','别先冲刺，架盾再收盾',
                             '不要架盾再收盾，而要架盾再收盾']:
                with self.subTest(ambiguous=sentence):self.assertEqual(extract(sentence,'架盾再收盾'),[])

            self.assertEqual(extract('不可终日流派，架盾再收盾','先架盾再收盾'),['片段练习：先架盾，再接收盾'])
            self.assertEqual(extract('缺慧冲不要冲刺，而要架盾再收盾','架盾再收盾'),[])
            self.assertEqual(extract('不先架盾再收盾','架盾再收盾'),[])

            self.assertEqual(list(ex.action_pairs('手动换弹再普通攻击')),[(('换弹','普攻'),False)])
            self.assertEqual(list(ex.action_pairs('不要手动换弹再普攻，而要换弹再普通攻击')),[(('换弹','普攻'),True)])
            self.assertEqual(extract('架盾再保留冲刺','架盾再冲刺'),[])
            self.assertEqual(extract('保留冲刺再普攻','冲刺再普攻'),[])

            for text in ['架盾再冲刺次数不足','架盾再冲刺留给躲招','架盾再冲刺位选慧冲',
                         '留一段冲刺再普攻','只剩一次冲刺再普攻','保留三次冲刺后普攻']:
                with self.subTest(resource=text):self.assertEqual(list(ex.action_pairs(text)),[])
            self.assertEqual(list(ex.action_pairs('先冲刺再普攻，留一段冲刺躲招')),[(('冲刺','普攻'),False)])

            for phrase in ['冲刺再普攻位选雷普','架盾再特攻冷却中','蓄力再普通攻击增伤','普攻后换弹速度提升',
                           '特攻再手动换弹的速度','普攻再特殊攻击的冷却时间','架盾再特攻留到收招时',
                           '冲刺再普攻祝福','冲刺再特攻CD还没好','架盾再特攻的直伤']:
                with self.subTest(attribute=phrase):self.assertEqual(list(ex.action_pairs(phrase)),[])
            self.assertEqual(list(ex.action_pairs('特攻冷却时，手动换弹后接普攻')),[])
            self.assertEqual(list(ex.action_pairs('特攻冷却中。手动换弹后接普攻')),[(('换弹','普攻'),False)])
            self.assertEqual(list(ex.action_pairs('换弹后普攻')),[(('换弹','普攻'),False)])
            self.assertEqual(list(ex.action_pairs('普攻增伤，架盾后收盾')),[(('架盾','收盾'),False)])
            self.assertEqual(list(ex.action_pairs('先冲刺再普攻位移')),[(('冲刺','普攻'),False)])
            self.assertEqual(list(ex.action_pairs('特攻起手后冲刺攻击')),[])

            for phrase in ['等自动换弹后普攻','打空弹匣自动换弹再普攻','特攻再换弹期间走位',
                           '自动装填后普攻','等换弹结束再普攻','先普攻再自动换弹']:
                with self.subTest(auto=phrase):self.assertEqual(list(ex.action_pairs(phrase)),[])
            self.assertEqual(list(ex.action_pairs('手动装填后普攻')),[(('换弹','普攻'),False)])

    def test_old_action_requires_complete_same_source_recheck(self):
        wk=SimpleNamespace(D=self.root,B=self.root,UID=95452931,read=self.read,save=self.save,busy=None,local=None)
        def load(name,path):
            spec=importlib.util.spec_from_file_location(name,path)
            mod=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        with patch.dict(sys.modules,worker=wk,psutil=SimpleNamespace(),
                        events38=SimpleNamespace(techniques=lambda *a:[],patterns=lambda *a:[]),
                        play39=SimpleNamespace(improve=lambda rows:None)):
            sys.modules['mine39']=load('mine39',SOURCE.parent/'mine39.py')
            ex=load('extract38',SOURCE.parents[1]/'v38/strategy39.py')
            ex.checked=lambda:{1:{},2:{}}
            ex.validate=lambda rows:[]
            (self.root/'src').mkdir()
            b=IDS[1]
            self.save('src/v32-lessons.json',[dict(mid=wk.UID,bv=b,tag='盾3',game=1)])
            for name in ['verified35','linked35']:self.save(name+'.json',{})
            other=IDS[0]
            self.save('src/v32-lessons.json',[dict(mid=wk.UID,bv=x,tag='盾3',game=1) for x in (b,other)])
            for job in self.jobs.values():job.update(pages=1)
            self.save('progress.json',dict(jobs=self.jobs))
            yes=dict(scene='冲刺再普攻',tip='',signals=['冲刺再普攻'])
            no=dict(yes,scene='不要冲刺再普攻')
            ex.pieces=lambda *args:iter([(1,0,yes)])
            original,_=ex.build(eligible={b})
            key,card=next(iter(original.items()))
            self.save('verified35.json',original)
            ex.pieces=lambda bv,j:iter([(1,0,no if bv==b else yes)])
            for eligible in [set(),{other}]:
                self.assertEqual(ex.build(eligible=eligible)[0],original)
            for field in ['chunks','pages']:
                self.jobs[b][field]=2
                self.save('progress.json',dict(jobs=self.jobs))
                self.assertEqual(ex.build(eligible={b})[0],original)
                self.jobs[b][field]=1
            self.save('progress.json',dict(jobs=self.jobs))
            fresh,metrics=ex.build(eligible={b,other})
            self.assertNotIn(key,fresh)
            self.assertEqual([x['bv'] for x in fresh.values()],[other])
            held=metrics['actionReview'][key]
            self.assertEqual(held['original'],card)
            self.assertEqual(held['reason'],'unsupported_sequence')
            self.assertEqual(self.read('verified35.json'),original)
            self.save(ex.OUT/'published.json',metrics)
            self.save('verified35.json',fresh)
            again,report=ex.build(eligible={b,other})
            self.assertEqual(again,fresh)
            self.assertEqual(report['actionReview'],metrics['actionReview'])

    def test_both_builders_only_see_reviewed_jobs(self):
        # Use the deployed-name equivalents without importing any production data.
        def load(name,path):
            spec=importlib.util.spec_from_file_location(name,path)
            module=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
        wk=SimpleNamespace(D=self.root,B=self.root,UID=95452931,read=self.read,save=self.save)
        with patch.dict(sys.modules,dict(worker=wk,events38=SimpleNamespace(
            techniques=lambda *args:[],patterns=lambda *args:[]),
            play39=SimpleNamespace(improve=lambda rows:None),
            ground39=SimpleNamespace(corroborate=lambda *args:None))):
            ex=load('extract38',SOURCE.parents[1]/'v38/strategy39.py')
            ex.checked=lambda:{1:{},2:{}}
            ex.validate=lambda rows:[]
            sys.modules['extract38']=ex
            coach=load('coach39',SOURCE.parent/'coach39.py')
            (self.root/'src').mkdir()
            coach.O.mkdir()
            b=IDS[1]
            self.save('src/v32-lessons.json',[dict(mid=95452931,bv=b,tag='盾3',tip='示例',game=1)])
            for name in ['approved','verified35','linked35']:self.save(name+'.json',{})
            self.save('profiles39.json',[])
            self.save('v39/sources.json',{b:dict(segments=1,bv=b,mid=95452931)})
            self.save('v39/'+b+'.six',dict(mid=95452931,bv=b,examined=1,fields={}))
            self.save(IDS[0]+'.full-note',None)
            ex.pieces=lambda bv,j:iter([])
            base,metrics=ex.build(eligible={b})
            self.assertEqual(set(metrics['audit']),{b})
            coach.build(base,eligible={b})
            stats=self.read('v39/summary.json')
            self.assertEqual(set(stats['review']),{b})
            self.assertEqual(stats['missing'],[])

if __name__=='__main__':unittest.main()
