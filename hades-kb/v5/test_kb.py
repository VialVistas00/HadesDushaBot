import json, unittest
from dusa_kb import ROOT, CARDS, retrieve, safe_fallback

class TestKB(unittest.TestCase):
    def test_all_queries(self):
        for name in ('train_v5','validation_v5'):
            for line in (ROOT/(name+'.jsonl')).read_text(encoding='utf8').splitlines():
                r=json.loads(line)
                with self.subTest(q=r['question']):
                    hit=retrieve(r['question']) or {}
                    if r['kind']=='insufficient':
                        self.assertFalse(hit.get('answer'))
                    else:
                        self.assertEqual(hit.get('intent'),r['kind'])
                        self.assertTrue(set(hit['sources']) & set(r['sources']))
                        self.assertTrue(safe_fallback(hit['answer']))

    def test_gameplay(self):
        for q,required,forbidden in [
            ('雅典娜的神圣冲刺有什么效果？',['反弹','一代','二代'],['Multiplier']),
            ('关羽形态怎么解锁',['不必通关','5 个非初始','阿喀琉斯','3 滴'],['委托日志','通关一次']),
            ('矛4升满要多少泰坦血',['15 滴'],['通关']),
            ('哈迪斯2神圣冲刺伤害是多少',['25 点'],['一代']),
            ('Hades II 神圣冲刺持续多久',['0.175'],['一代']),
            ('一代神圣冲刺各品质伤害',['16 点'],['0.175','二代']),
            ('矛四为什么能吸血',['旋转'],['解锁']),
            ('怎么去地表',['摩吕草','余烬','暗影'],['玄象砂']),
            ('盾三是啥',['宙斯'],['贝奥武夫']),
            ('弓四怎么解锁',['阿尔忒弥斯','5 滴'],['宙斯']),
            ('致命攻击有什么效果',['暴击'],[])]:
            with self.subTest(q=q):
                answer=(retrieve(q) or {}).get('answer','')
                for text in required:self.assertIn(text,answer)
                for text in forbidden:self.assertNotIn(text,answer)
        self.assertTrue(any('NPCData.lua:7510' in s for s in retrieve('关羽形态怎么解锁')['sources']))
    def test_v5(self):
        for question,text in [('地表怎么去','畅通无阻'),('咋上地表','摩吕草'),('地表为什么掉血','青苔'),('打完堤丰地表又锁了','真结局'),
            ('海上风暴怎么出','海神冲刺不算'),('二代天雷地火前置','炙烤之环'),('弓四能出致命齐射吗','不能同时选'),
            ('弓四专属锤子','脉冲射击'),('杜莎的心锁怎么解','13 项'),('塔纳托斯好感','8 个'),('墨纪好感怎么解锁','卧室'),
            ('骷髅仔送仙酒','剑一'),('二代火山打击伤害多少','400'),('二代月相更替持续多久','4 秒')]:
            self.assertIn(text,(retrieve(question) or {}).get('answer',''),question)
        for question in ('一代神圣冲刺反弹持续多久','废弃披肩什么效果','足备多少魔力'):
            self.assertFalse((retrieve(question) or {}).get('answer'))
        self.assertEqual(len([r for r in CARDS if r['intent']=='duo']),65)
        self.assertEqual(len(json.loads((ROOT/'dynamic_audit.json').read_text(encoding='utf8'))),613)

    def test_wrong_evidence(self):
        for q in ('哈迪斯2关羽形态怎么解锁','神圣冲刺什么时候加入的','神圣冲刺和关羽形态哪个好','如何操作电脑','弓四怎么配祝福','二代神圣冲刺解锁条件','关羽形态的基础伤害是多少'):
            self.assertFalse((retrieve(q) or {}).get('answer'),q)
        for a in ('BaseValue = 10','NO_ANSWER','TraitData.lua:2850','DamageMultiplier','{Tooltip}'):
            self.assertFalse(safe_fallback(a))
if __name__=='__main__':unittest.main()
