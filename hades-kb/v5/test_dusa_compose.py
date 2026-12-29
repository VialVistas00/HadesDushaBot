from pathlib import Path
import unittest
import dusa_compose
import dusa_query as dq
import dusa_router as router

RAW=Path(__file__).resolve().parent.parent / 'raw'

class ComposedAnswers(unittest.TestCase):
    def result(self,q):
        result=router.ask(q,lambda _:False,lambda *a:self.fail('should not free-generate'),lambda _:('',0))
        self.assertEqual(result.get('retrieval'),'reviewed-query',q)
        self.assertTrue(result['sources'])
        self.assertEqual(result['evidence_chars'],len(result['answer']))
        return result

    def test_old_wrong_topics(self):
        for q,need,avoid in [
             ('一代矛4 关羽形态 的回血怎么触发','旋刃','唤醒'),
             ('关羽矛吸血怎么触发','普通戳刺','泰坦之血'),
             ('一代盾3 宙斯形态 问下 雷特配静电释放要注意什么','敌人发起攻击','锤子'),
             ('二代黑4 湿婆形态 我用 ,新手如何走位','侧面','自动走位'),
             ('二代杖3 摩墨斯形态 没蓝了用法阵还是继续蓄力','明光汇流','用法阵来补充能量'),
             ('二代法杖三没魔了怎么办','普通攻击','无消耗蓄力'),
             ('怎么在剧情上真正击败提丰','吉加罗斯','观察抬手'),
             ('厄运能吃到尚方加成吗','伤害结算','必定生效')]:
            with self.subTest(q=q):
                a=self.result(q)['answer']
                self.assertIn(need,a)
                self.assertNotIn(avoid,a)

    def test_attack_vs_cast(self):
        a=self.result('盾三雷特落雷有冷却吗')['answer']
        self.assertIn('0.3 秒',a)
        self.assertIn('0.2 秒',a)
        self.assertIn('不能直接',a)

    def test_limits(self):
        for q in ['哈二矛4回血怎么触发','矛4每次回血多少','矛4回血和解锁条件',
                  '黑4怎么躲提丰的攻击','黑4蓄力伤害数值','盾三雷特配静电释放怎么解锁',
                  '盾三雷特配静电释放伤害多少','视频里盾三雷特配静电释放','盾3雷特配静电释放怎么打50热',
                  '杖3没蓝了用哪张卡牌','杖3消耗多少魔力','杖3赫拉回蓝消耗多少','法杖三没蓝怎么打30恐惧']:
            self.assertIsNone(dusa_compose.retrieve(q,dq.scope_for(q)),q)

    @unittest.skipUnless((RAW/'hades2/Scripts/PowersLogic.lua').is_file(),'local snapshot absent')
    def test_sources(self):
        excerpts={}
        for ref in dusa_compose.THUNDER+dusa_compose.MANA:
            name,lines=ref.split(':')
            start,end=map(int,lines.split('-'))
            text=(RAW/name).read_text(encoding='utf-8-sig').splitlines()
            self.assertGreaterEqual(len(text),end)
            excerpts.setdefault(name,[]).append('\n'.join(text[start-1:end]))
        def blocks(name):return '\n'.join(excerpts[name])
        self.assertIn('0.3',blocks('hades1/Scripts/TraitData.lua'))
        self.assertIn('ImmunityDuration',blocks('hades1/Game/Projectiles/PlayerProjectiles.sjson'))
        self.assertIn('ZeusAttackBolt',blocks('hades1/Scripts/EnemyAI.lua'))
        self.assertIn('CheckApolloManaRestore',blocks('hades2/Scripts/PowersLogic.lua'))
        self.assertIn('ReserveMana',blocks('hades2/Scripts/PowersLogic.lua'))
        self.assertIn('CurrentRun.Hero.Mana + delta < 0',blocks('hades2/Scripts/ManaLogic.lua'))
        for god in ['Apollo','Hera']:
            self.assertIn('Slot = "Mana"',blocks('hades2/Scripts/TraitData_'+god+'.lua'))
if __name__=='__main__':unittest.main()
