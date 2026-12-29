import unittest

import dusa_query as dq
import dusa_fallback as f

class QueryContractTests(unittest.TestCase):
    def test_untrusted_model_cannot_switch_to_example_boon(self):
        for q,expected in [
            ('杖3怎么玩（详细点）','摩墨斯形态'),
            ('二代杖3 摩墨斯形态 怎么玩','摩墨斯形态'),
            ('战冲的数值','利刃冲刺'),
            ('盾三雷特搭配静电释放怎么样','雷霆乱舞'),
            ('二代火山打击消耗多少魔力','火山打击'),
            ('二代暗影之炬墨利诺厄形态 炬1的技能干嘛的','墨利诺厄形态')
        ]:
            with self.subTest(q=q):
                cards=f.related_cards(q,{'神圣冲刺','关羽形态','暗影'})
                self.assertIn(expected,str(cards))
                self.assertTrue(cards)
                self.assertFalse(any(r['names'][0] in ('神圣冲刺','关羽形态','暗影') for r in cards))
        self.assertEqual(f.related_cards('扎格列欧斯是谁',{'神圣冲刺'}),[])
        self.assertEqual(f.related_cards('视频中盾3怎么玩',{'神圣冲刺'}),[])

    def test_all_forms_and_aliases(self):
        self.assertEqual(len(dq.WEAPONS),48)
        for id,row in dq.WEAPONS.items():
            for alias in row['aliases']:
                with self.subTest(id=id,alias=alias):
                    q=alias+'怎么玩'
                    s=dq.scope_for(q)
                    self.assertEqual(s.weapons,(id,))
                    self.assertFalse(s.conflict)
                    self.assertEqual(s.game,dq.game(row['game']))
                    cards=dq.pick_cards(q,{'神圣冲刺'},s)
                    self.assertEqual(cards[0]['id'],'form:'+id)
                    self.assertTrue(all(r['game']==s.game for r in cards))
                    self.assertTrue(all(r['sources'] for r in cards))

    def test_all_slots_match_game(self):
        self.assertEqual(sum(map(len,dq.LEXICON['slots'].values())),85)
        for key,rows in dq.LEXICON['slots'].items():
            for row in rows:
                g=dq.game(row['game'])
                with self.subTest(key=key,g=g):
                    q=dq.tag(g)+key+'怎么用'
                    cards=f.related_cards(q,{'神圣冲刺'})
                    self.assertEqual([(r['game'],r['names'][0]) for r in cards],[(g,row['name'])])

    def test_conflicting_questions_and_unverified_numbers(self):
        for q in ['哈二盾三特攻','二代战冲','二代杖3和盾三','一代和二代的冲刺对比','雷普怎么玩']:
            with self.subTest(q=q):
                self.assertTrue(dq.scope_for(q).conflict)
                self.assertEqual(f.related_cards(q,{'神圣冲刺'}),[])
        for q in ['弓3热怎么玩','弓42热怎么选锤','二代法杖2级','战衣3恐惧','盾2秒能蓄力吗']:
            self.assertFalse(dq.scope_for(q).weapons,q)
        for q in ['二代火山打击消耗多少魔力','一代神圣冲刺反弹几秒','杖3蓄力几秒','利刃冲刺的数值']:
            flow=[]
            def stub(sys,*args):
                flow.append(sys)
                return '建议|神圣冲刺'
            self.assertEqual(f.resolve(q,stub,lambda _:('',0))['retrieval'],'unconfirmed',q)
            self.assertNotIn(f.COACH,flow)
            self.assertNotIn(f.WRITE,flow)

    def test_generated_subject_and_edition_must_remain_bound(self):
        s=dq.scope_for('二代杖3怎么玩')
        self.assertFalse(f.consistent('用神圣冲刺反弹攻击。',s,'杖3 Ω攻击会重复生效'))
        self.assertFalse(f.consistent('用杖2的法阵。',s,'杖3 Ω攻击会重复生效'))
        self.assertFalse(f.consistent('一代的效果也一样。',s,'杖3 Ω攻击会重复生效'))
        self.assertTrue(f.consistent('先用Ω攻击，再侧移。',s,'杖3 Ω攻击会重复生效'))

if __name__=='__main__':unittest.main()
