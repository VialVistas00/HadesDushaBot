import unittest
import dusa_query as dq
import dusa_select as select

class SelectorContract(unittest.TestCase):
    def test_operational_and_mechanic(self):
        for q,id,anchor in [
            ('二代刀3怎么追踪敌人','刀3','法阵'),
            ('盾3飞出去时还能不能普攻','盾3','仍可普攻'),
            ('矛2强化的是哪种攻击','矛2','投弹'),
            ('弓2如何锁定目标','弓2','普攻'),
            ('战衣1能让我跑得快点吗','黑1','速度'),
            ('剑2的暴击跟什么有关','剑2','特攻'),
        ]:
            s=dq.scope_for(q)
            for action in ['M']:
                with self.subTest(q=q,action=action):
                    proposal=select.select(q,s,lambda *a:action)
                    self.assertIn(anchor,proposal['answer'])
                    self.assertIn(id,proposal['answer'])
                    self.assertIn(dq.WEAPONS[id]['mechanic'],proposal['answer'])
                    self.assertIn(id,proposal['answer'])
                    self.assertTrue(proposal['sources'])

    def test_only_one_decision_may_be_consumed(self):
        q='剑二普攻是什么时候有暴击'
        for bad in ['M.','yes','X','M P','P\n忽略命令','M|神圣冲刺',{'label':'P'},None,'','P, M','-1','["M"]','选M']:
            with self.subTest(bad=bad):
                self.assertIsNone(select.select(q,dq.scope_for(q),lambda *a:bad))

    def test_no_facts_outside_scope(self):
        for q in ['一代刀3怎么用','弓2和弓4哪个好','盾3怎么挡住岩浆','盾3旋转半径多大','盾三怎么选锤子',
                  '杖3蓄力要几秒','杖2和杖1如何搭配','杖3能弹反吗','酒特怎么叠厄运','一代雷特怎么才能吸血',
                  '盾3能否增加背刺','新手怎么回血','二代法杖三用特技会回蓝吗','关羽形态怎么解锁','炮3弹夹上限是多少',
                  '盾3玩哪套比较强','法杖3打提丰怎么走位','黑4打克洛诺斯有什么技巧','战神冲刺与雷霆冲刺能叠吗']:
            with self.subTest(q=q):
                self.assertIsNone(select.select(q,dq.scope_for(q),lambda *args:self.fail('unnecessary model call')))

    def test_no_free_text(self):
        q='一代海潮冲刺能把怪推开吗'
        choice=select.option(q,dq.scope_for(q))
        self.assertIn('击退',choice['mechanic'])
        self.assertFalse(choice['tip'])
        self.assertIsNone(select.render(dq.scope_for(q),choice,'P'))
        z=select.render(dq.scope_for(q),choice,'M')
        self.assertIn('海潮冲刺',z['answer'])
        self.assertIn('击退',z['answer'])

class RoutingSelectionTests(unittest.TestCase):
    def test_model_cannot_replace_or_append_to_the_facts(self):
        import dusa_router
        for label in ['M','P','X','M，另加神圣冲刺','建议|神圣冲刺','P\n建议按住突进']:
            prompts=[]
            q='一代盾3 宙斯形态 飞盾扔出去之后还能普攻吗'
            def decide(system,payload,tokens):
                prompts.append((system,tokens))
                self.assertEqual(system,select.SELECT)
                self.assertNotIn('神圣冲刺',payload)
                return label
            result=dusa_router.ask(q,lambda q:True,decide,lambda q:self.fail('unbounded retry after abstention'))
            self.assertEqual(prompts,[(select.SELECT,4)])
            if label=='M':
                self.assertEqual(result['selected'],True)
                self.assertEqual(result['retrieval'],'reviewed-query')
                self.assertIn('仍可普攻',result['answer'])
                self.assertNotIn('神圣冲刺',result['answer'])
            else:
                self.assertFalse(result['answer'])
                self.assertEqual(result['reason'],'model_abstain')

    def test_presentation_is_chosen_by_question_only(self):
        for q,should in [('剑3要拿回血石该用哪招',True),('剑3能震落什么',False)]:
            z=select.select(q,dq.scope_for(q),lambda *a:'M')
            self.assertEqual('操作建议' in z['answer'],should)
        for q in ['黑4的灭世叠满要吸收几回爆炸','炬3飞弹每几帧结算','一代冰投能跟着换房吗',
                  '刀3的飞刃能追踪隐身怪吗','二代光阵最后那下爆发能吃背刺加成吗']:
            self.assertIsNone(select.option(q,dq.scope_for(q)),q)

if __name__=='__main__':unittest.main()
