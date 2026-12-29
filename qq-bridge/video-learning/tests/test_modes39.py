"""Run the real validation functions with isolated stores in both interpreter modes."""
import contextlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SRC=Path(__file__).resolve().parents[1]/'state/v39'
BV='BV0000000001'

class Modes(unittest.TestCase):
    def test_subprocess_modes(self):
        for flags in ([],['-O']):
            with self.subTest(flags=flags),tempfile.TemporaryDirectory() as cwd:
                child=subprocess.run([sys.executable,'-I','-B',*flags,'-X','utf8',__file__],
                                     cwd=cwd,capture_output=True,encoding='utf8',timeout=15)
                self.assertEqual(child.returncode,0,child.stderr)

if __name__=='__main__':
    class Guards(unittest.TestCase):
        def setUp(self):
            tmp=tempfile.TemporaryDirectory()
            self.addCleanup(tmp.cleanup)
            root=Path(tmp.name)
            self.enterContext(contextlib.chdir(root))
            (root/'v39').mkdir()
            def save(p,data):Path(p).write_text(json.dumps(data),'utf8')
            def read(p):return json.loads(Path(p).read_text('utf8'))
            wk=SimpleNamespace(read=read,save=save,D=root,B=root,UID=42,busy=lambda:False,local=None)
            ex=SimpleNamespace(checked=lambda:None,validate=lambda data:[],build=lambda **kw:({},dict(audit={BV:{}})))
            self.enterContext(patch.object(sys,'path',[str(SRC),*sys.path]))
            self.enterContext(patch.dict(sys.modules,worker=wk,extract38=ex,media=SimpleNamespace(api=None),
                              psutil=SimpleNamespace(),ground39=SimpleNamespace(corroborate=lambda *a:None)))
            import coach39,mine39,review39
            self.c,self.m,self.r,self.save=coach39,mine39,review39,save
            save('approved.json',{})
            save('verified35.json',{'prior':{}})
            save('profiles39.json',[])
            save('progress.json',dict(jobs={BV:dict(full=True,chunks=1)}))
            save('v39/summary.json',dict(review={BV:{}},missing=[]))

        def test_source(self):
            for change in [dict(mid=9),dict(bv='BV0000000002'),dict(examined=2),dict(examined=True)]:
                with self.subTest(change=change):
                    self.save('v39/sources.json',{BV:dict(mid=42,bv=BV,segments=1)})
                    self.save('v39/'+BV+'.six',dict(mid=42,bv=BV,examined=1,fields={})|change)
                    with self.assertRaises(ValueError):self.c.build({})
            for change in [dict(mid=9),dict(bv='BV0000000002'),dict(segments=True)]:
                with self.subTest(change=change):
                    self.save('v39/'+BV+'.six',dict(mid=42,bv=BV,examined=1,fields={}))
                    self.save('v39/sources.json',{BV:dict(mid=42,bv=BV,segments=1)|change})
                    with self.assertRaises(ValueError):self.c.build({})

        def strategy(self):
            import importlib.util
            spec=importlib.util.spec_from_file_location('fixture_strategy',SRC.parent/'v38/strategy39.py')
            mod=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.ROOT=Path.cwd()/'kb'
            mod.RAW=mod.ROOT/'raw'
            return mod

        def game_files(self):
            return {
              'hades1/Scripts/TraitData.lua':'TraitData = {\nInstantChillKill = { OnDamageEnemyFunction = { FunctionName = "CheckChillKill", FunctionArgs = { ChillDeathThreshold = 0.10, } } } }',
              'hades1/Scripts/TraitScripts.lua':'function CheckChillKill( args, attacker, victim )\n if attacker == CurrentRun.Hero and victim.Slowed and not victim.IsDead and victim.Health / victim.MaxHealth <= args.ChillDeathThreshold and ( victim.Phases == nil or victim.CurrentPhase == victim.Phases ) then\n FireWeaponFromUnit({ Weapon = "DemeterChillKill", })',
              'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson':'Id = "InstantChillKill"\n DisplayName = "严冬收割"'
            }

        def test_game_evidence(self):
            import hashlib
            mod=self.strategy()
            cards=mod.ROOT/'v5/cards.json'
            cards.parent.mkdir(parents=True)
            cards.write_bytes(b'[]')
            audit=Path('state/brain-v2/study-audit.json')
            audit.parent.mkdir(parents=True)
            sha=lambda data:hashlib.sha256(data).hexdigest()
            self.save(audit,dict(inputs={'cards.json':sha(cards.read_bytes())}))
            files=self.game_files()
            def stage(old='',new=''):
                hashes={}
                for f,text in files.items():
                    path=mod.RAW/f
                    path.parent.mkdir(parents=True,exist_ok=True)
                    data=text.replace(old,new).encode()
                    path.write_bytes(data)
                    hashes[f]=sha(data)
                self.save('manifest38.json',hashes)
            stage()
            self.assertIn('严冬收割',mod.checked()[1])
            cards.write_bytes(b'[] ')
            with self.assertRaises(ValueError):mod.checked()
            cards.write_bytes(b'[]')
            for old,new in [('TraitData =','Other ='),('0.10','0.105'),('0.10','0.20'),('victim.Slowed','not victim.Slowed'),
                            ('CurrentRun.Hero','other'),('<=','<'),('victim.CurrentPhase ==','victim.CurrentPhase ~='),
                            ('严冬收割','别的名字'),('InstantChillKill"','Unrelated"')]:
                with self.subTest(old=old,new=new):
                    stage(old,new)
                    with self.assertRaises(ValueError):mod.checked()

        def test_manifest_snapshot(self):
            import hashlib
            mod=self.strategy()
            cards=mod.ROOT/'v5/cards.json'
            cards.parent.mkdir(parents=True)
            audit=Path('state/brain-v2/study-audit.json')
            audit.parent.mkdir(parents=True)
            script='hades2/Scripts/TraitData.lua'
            extra='hades2/Scripts/TraitData_extra.lua'
            zh='hades2/Game/Text/zh-CN/TraitText.zh-CN.sjson'
            files={script:'TraitData = { Known = {} }',extra:'TraitData = { Unknown = {} }',zh:'Id = "Known"\nDisplayName = "登记技能"\n}\nId = "Unknown"\nDisplayName = "额外技能"\n}' }
            for name,text in files.items():
                path=mod.RAW/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(text.encode())
            self.save(cards,[dict(game='hades2',intent='effect',id=key,names=[name],sources=[zh+(':1-3' if key=='Known' else ':4-6')],
                                  answer='造成额外伤害') for key,name in [('Known','登记技能'),('Unknown','额外技能')]])
            self.save(audit,dict(inputs={'cards.json':hashlib.sha256(cards.read_bytes()).hexdigest()}))
            self.save('manifest38.json',{k:hashlib.sha256(files[k].encode()).hexdigest() for k in (zh,script)})
            reads=[]
            load=mod.load
            def once(path):
                reads.append(path)
                text=load(path)
                if path==mod.RAW/script:path.write_text('Changed = {','utf8')
                return text
            mod.load=once
            # Missing mandatory Hades I evidence must fail, before any
            # unregistered file is opened.
            with self.assertRaises(ValueError):mod.checked()
            self.assertNotIn(mod.RAW/extra,reads)

            mod.load=load
            files.update(self.game_files())
            manifest={}
            for name,text in files.items():
                path=mod.RAW/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(text.encode())
                if name!=extra:manifest[name]=hashlib.sha256(text.encode()).hexdigest()
            self.save('manifest38.json',manifest)
            self.assertEqual(set(mod.checked()[2]),{'登记技能'})
            reads.clear()
            mod.load=once
            self.assertEqual(set(mod.checked()[2]),{'登记技能'})
            self.assertEqual(reads.count(mod.RAW/script),1)
            with self.assertRaises(ValueError):mod.checked()
            mod.load=load
            (mod.RAW/script).write_bytes(files[script].encode())
            del manifest[zh]
            self.save('manifest38.json',manifest)
            with self.assertRaises(ValueError):mod.checked()

        def test_translation_references(self):
            import hashlib
            mod=self.strategy()
            cards=mod.ROOT/'v5/cards.json'
            cards.parent.mkdir(parents=True)
            audit=Path('state/brain-v2/study-audit.json')
            audit.parent.mkdir(parents=True)
            zh='hades2/Game/Text/zh-CN/TraitText.zh-CN.sjson'
            files=self.game_files()
            files['hades2/Scripts/TraitData.lua']='TraitData = { Known = {} }'
            files[zh]='\n'.join(['Id = "Known"','InheritFrom = "Base"','DisplayName = "登记技能"','}',
                                'Id = "Other"','DisplayName = "相邻技能"','Description = "误用描述"','}',
                                'Id = "Known"','Description = "误用描述"','}'])
            manifest={}
            for name,text in files.items():
                path=mod.RAW/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(text.encode())
                manifest[name]=hashlib.sha256(text.encode()).hexdigest()
            self.save('manifest38.json',manifest)
            def lookup(name,*spans):
                self.save(cards,[dict(game='hades2',intent='effect',id='Known',names=[name],
                                      sources=[zh+':'+span for span in spans],answer='造成额外伤害')])
                self.save(audit,dict(inputs={'cards.json':hashlib.sha256(cards.read_bytes()).hexdigest()}))
                return mod.checked()[2]
            for name,span in [('相邻技能','1-8'),('误用描述','9-11'),('登记技能','1-99'),
                              ('登记技能','1-8'),('登记技能','0-4'),('登记技能','4-1'),('登记技能','x-y')]:
                with self.subTest(name=name,span=span):self.assertEqual(lookup(name,span),{})
            valid=lookup('登记技能','1-99','1-4')
            self.assertEqual(valid['登记技能'][1][0],zh+':1-4')

        def test_trait_locations(self):
            mod=self.strategy()
            text="""Other = { Wrong = {} }
TraitData = {
 Active = { Nested = {}, Icon = "}" },
 --[=[ Hidden = {} ]=]
 -- Ghost = {}
 Message = [[
  Pretend = {}
 ]],
 Duplicated = {},
 Duplicated = {},
}
OverwriteTableKeys( TraitData, {
 Extra = { Active = {} },
})
TraitSetData.Base = { Registered = {} }
OverwriteTableKeys( TraitData, TraitSetData.Base )
TraitSetData.Ignored = { Invalid = {} }
"""
            self.assertEqual(mod.trait_locations({'a':text}),{
                'Active':'a:3','Extra':'a:13','Registered':'a:15'})
            self.assertNotIn('Active',mod.trait_locations({'a':text,'b':'TraitData = { Active = {} }'}))
            with self.assertRaises(ValueError):mod.trait_locations({'bad':'TraitData = { Open = {}'})

        def test_old_publisher(self):
            mod=self.strategy()
            for cards in [{},{'prior':dict(version=37)}]:
                with self.subTest(cards=cards):
                    mod.build=lambda:(cards,{})
                    with self.assertRaises(ValueError):mod.stage(True)
                    self.assertEqual(mod.read('verified35.json'),{'prior':{}})

        def test_miner(self):
            for bv,mid in [(BV,9),('../wrong',42)]:
                with self.subTest(bv=bv),self.assertRaises(ValueError):
                    self.m.mine(dict(mid=mid,bv=bv,title='t',desc=''),lambda _:self.fail('model reached'),[])

        def test_publication(self):
            r=self.r
            commits=[]
            r.commit=lambda *args:commits.append(args)
            r.subprocess=SimpleNamespace(run=lambda *a,**kw:SimpleNamespace(returncode=0))
            valid=dict(version=38,verified=True,refs=['proof'])
            for delta in [None,dict(version=37),dict(verified=False),dict(verified='yes'),dict(refs=[]),dict(refs=[' '])]:
                with self.subTest(delta=delta):
                    r.build=lambda *a,**kw:({} if delta is None else {'prior':valid|delta},{})
                    with self.assertRaises(ValueError):r.publish({BV})
            r.build=lambda *a,**kw:({'prior':valid},{})
            r.extract38.validate=lambda _:['prior']
            with self.assertRaises(ValueError):r.publish({BV})
            self.assertEqual(commits,[])
            r.extract38.validate=lambda _:[]
            r.publish({BV})
            self.assertEqual(len(commits),1)
    unittest.main(defaultTest='Guards')
