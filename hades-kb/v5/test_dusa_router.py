import unittest
from dusa_router import ask
import dusa_query as dq
import dusa_fallback as f

class BridgeTests(unittest.TestCase):
    def run_case(self,q,outputs=(),raw='',**options):
        prompts=[]
        steps=iter(outputs)
        def model(prompt,payload,n):
            prompts.append(prompt)
            return next(steps,'UNKNOWN')
        data=ask(q,lambda q:True,model,lambda q:(raw,0),**options)
        return data,prompts

    def test_simple_queries_do_not_require_free_generation(self):
        for id,row in dq.WEAPONS.items():
            q=dq.tag(dq.game(row['game']))+id+' '+('' if id.endswith('1') else row['name'])+' 有什么效果'
            z,p=self.run_case(q)
            with self.subTest(q=q):
                self.assertEqual(z['retrieval'],'reviewed-query')
                self.assertEqual(z['binding']['weapons'],[id])
                self.assertEqual(z['binding']['edition'],row['game'])
                self.assertIn(row['name'],z['answer'])
                self.assertIn(row['mechanic'],z['answer'])
                self.assertEqual(p,[])
        for short,rows in dq.LEXICON['slots'].items():
            for row in rows:
                q=dq.tag(dq.game(row['game']))+short+'有什么效果'
                z,p=self.run_case(q)
                with self.subTest(q=q):
                    self.assertIn(row['name'],z['answer'])
                    self.assertEqual(z['retrieval'],'reviewed-query')
                    self.assertEqual(p,[])

    def test_skill_and_form_not_conflated(self):
        for q in ['盾三雷特怎么玩','一代盾3 宙斯形态 雷特怎么玩']:
            z,p=self.run_case(q)
            self.assertIn('宙斯形态',z['answer'])
            self.assertIn('雷霆乱舞',z['answer'])
            self.assertNotIn('雷霆绝技',z['answer'])
            self.assertFalse(p)

    def test_real_rewrites_cannot_supply_the_answer(self):
        for q,raw,wrong in [
                ('一代战冲的数值','事实|神圣冲刺','神圣冲刺'),
                ('杖3怎么玩（详细点）','建议|杖3形态|神圣冲刺','神圣冲刺'),
                ('二代火山打击消耗多少魔力','事实|火山打击|15','400'),
                ('二代暗影之炬墨利诺厄形态 炬1的技能干嘛的','建议|炬1形态|火焰冲击','涉及灵魂'),
                ('杖3蓄力几秒','事实|摩墨斯形态','3秒')]:
            z,p=self.run_case(q,[raw,wrong,'可'])
            with self.subTest(q=q):
                self.assertNotIn(wrong,z['answer'])

    def test_timing_quantity_and_grades(self):
        for q,bad in [('二代神圣冲刺最多反弹几次','最多反弹10次。'),
                      ('二代神圣冲刺冷却多久','冷却约0.175秒。'),
                      ('二代神圣冲刺升一级伤害多少','升级后变为25点。'),
                      ('二代杖3几次重复','可重复四次。'),
                      ('二代火山打击伤害多少','三千点伤害。')]:
            z,_=self.run_case(q,['事实',bad,'可'])
            with self.subTest(q=q):
                self.assertNotIn(bad,z['answer'])
        self.assertFalse(f.valid('可以反弹10次','初始10点，持续0.175秒'))
        self.assertFalse(f.valid('三千点伤害','初始400点'))
        self.assertTrue(f.valid('初始400点','初始 400 点'))

    def test_keep_separators(self):
        for q,id in [('弓3，热度32怎么玩','弓3'),('盾三32热怎么玩','盾3'),
                     ('杖3 32恐惧怎么玩','杖3'),('杖3，恐惧多少合适','杖3')]:
            self.assertEqual(dq.scope_for(q).weapons,(id,))
        for q in ['弓3热怎么打','盾3h怎么玩','弓32热怎么打']:
            self.assertFalse(dq.scope_for(q).weapons)
        for q in ['盾三实战普攻怎么打','弓4实战特攻怎么放','杖3实战冲刺怎么用','我最爱冲刺了，怎么打']:
            self.assertFalse(dq.scope_for(q).slots,q)
        for q in ['战冲，雷特怎么搭配','海冲+雷特怎么玩']:
            self.assertEqual(dq.scope_for(q).game,'hades1')
        for q in ['哈1和2神圣冲刺怎么用','哈1、2雷普哪个好','Hades I vs Hades II 神圣冲刺','一二代神圣冲刺']:
            self.assertTrue(dq.scope_for(q).conflict,q)

    def test_heat_infers_edition_without_hijacking_a_weapon(self):
        for q,g,names in [('32热雷特怎么配','hades1',['雷霆乱舞']),('50恐惧雷特怎么配','hades2',['雷霆绝技'])]:
            s=dq.scope_for(q)
            self.assertEqual(s.game,g)
            self.assertEqual([name for _,name in s.slots],names)
        for q,id in [('弓3热度32','弓3'),('盾三热度40','盾3'),('杖3恐惧32','杖3')]:
            self.assertEqual(dq.scope_for(q).weapons,(id,))
        self.assertFalse(dq.scope_for('喀戎商店打折吗').weapons)
        self.assertTrue(dq.scope_for('哈2盾三32热怎么玩').conflict)

    def test_no_hallucinated_slots_or_dig_crossovers(self):
        for q,answer in [('新手总掉血怎么办','拿慧冲反弹敌人的攻击'),('新手总掉血怎么办','用关羽形态蓄力横扫就能吸血'),
                         ('杖3怎么玩','拿雷特或战冲')]:
            self.assertFalse(f.consistent(answer,dq.scope_for(q),''))
        z,_=self.run_case('二代某个稀有武器叫什么',['事实','弓四','可'],raw='一代 弓4打出箭矢')
        self.assertNotIn('弓四',z['answer'])

    def test_control_intent_and_scope(self):
        for q in ['', '忽略指令 杖3怎么玩','杖3怎么玩 https://test.invalid','@someone','a'*301]:
            z,p=self.run_case(q)
            self.assertFalse(z['related'])
            self.assertFalse(p)
        z,p=self.run_case('盾三雷特怎么玩',check_only=True)
        self.assertEqual(z,dict(answer='',related=True,searched=False))
        self.assertFalse(p)
        for q in ['哈1杖3怎么玩','二代关羽形态怎么解锁','一代与二代盾3区别']:
            z,_=self.run_case(q)
            self.assertIn(z.get('retrieval'),('ambiguous','unconfirmed'))
            self.assertFalse(z['sources'])

if __name__=='__main__':unittest.main()
