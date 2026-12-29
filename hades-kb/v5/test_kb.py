import json, unittest
from dusa_kb import ROOT, CARDS, retrieve, safe_fallback, version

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

    def test_edition_aliases_and_comparisons(self):
        for label,game,value in [('哈1','hades1','16 点'),('哈一','hades1','16 点'),
            ('哈２','hades2','25 点'),('哈二','hades2','25 点'),('哈迪斯Ⅰ','hades1','16 点'),
            ('黑帝斯Ⅱ','hades2','25 点'),('Hades I','hades1','16 点'),('Hades II','hades2','25 点')]:
            q=label+'神圣冲刺初始伤害是多少'
            with self.subTest(q=q):
                self.assertEqual(version(q),game)
                r=retrieve(q)
                self.assertIn(value,r['answer'])
                self.assertTrue(all(s.startswith(game+'/') for s in r['sources']))
        for prefix in ('一代和二代','哈1和哈2','一二代','Hades I 和 Hades II',
                       '哈迪斯1和2','黑帝斯Ⅰ和Ⅱ','Hades I vs Hades II'):
            with self.subTest(prefix=prefix):
                self.assertEqual(version(prefix),'')
                both=retrieve(prefix+'神圣冲刺伤害是多少')['answer']
                self.assertIn('【一代】',both)
                self.assertIn('【二代】',both)
                self.assertFalse((retrieve(prefix+'神圣冲刺持续多久') or {}).get('answer'))
                self.assertFalse((retrieve(prefix+'怎么去地表') or {}).get('answer'))

    def test_scoped_queries_ignore_unrelated_title_fragments(self):
        # These include the actual weapon and aspect prefixes sent by the bridge.
        for q,required in [('一代索心弓罗摩形态 弓4该怎么解锁','阿尔忒弥斯'),
            ('一代永恒之矛关羽形态 矛4该怎么解锁','5 个非初始'),
            ('一代狮鹫坚炮路西法形态 炮4升满总共几滴泰坦之血','15 滴'),
            ('二代暗影之炬摩罗斯形态 炬2有什么效果','爆炸'),
            ('一代索心弓第三形态是谁','赫拉'),('一代索心有什么效果','瞄准'),
            ('二代暗影有什么效果','咒语'),('二代永恒有什么效果','减缓')]:
            with self.subTest(q=q):
                self.assertIn(required,(retrieve(q) or {}).get('answer',''))
        for q in ('暗影之炬有什么效果','永恒之矛有什么效果','索心弓有什么效果',
                  '弓42热怎么选锤子','弓42热怎么拿致命齐射','弓4宙斯祝福怎么强化'):
            with self.subTest(q=q):
                self.assertFalse((retrieve(q) or {}).get('answer'))

    def test_spell_cost_and_numeric_focus(self):
        for q in ('二代女巫之杖摩墨斯形态 杖3魔力消耗多少','二代女巫之杖摩墨斯形态 杖3需要材料',
                  '二代火山打击消耗多少魔力','二代火山打击持续多久','二代神圣冲刺升级后伤害多少',
                  '二代神圣冲刺升到2级伤害多少','神圣冲刺最多反弹几次','神圣冲刺冷却多久',
                  '神圣冲刺升一级伤害多少','弓4消耗多少魔力','关羽形态满级伤害是多少'):
            with self.subTest(q=q):
                self.assertFalse((retrieve(q) or {}).get('answer'))
        self.assertIn('+5魔力',retrieve('二代映射敲打消耗多少魔力')['answer'])
        self.assertIn('0.175',retrieve('哈2神圣冲刺反弹几秒')['answer'])

    def test_typhon_alone_does_not_imply_a_locked_door(self):
        for q in ('地表提丰怎么打','二代地表堤丰怎么打'):
            self.assertFalse((retrieve(q) or {}).get('answer'))
        self.assertEqual(retrieve('打完提丰地表还会掉血吗')['intent'],'surface')
        self.assertEqual(retrieve('打完堤丰地表又被封锁了')['intent'],'relock')

    def test_thanatos_person_aspect_and_arcana(self):
        for q,kind,part in [('死神是谁','identity','塔纳托斯'),
                           ('死神斧是哪个形态','identity','斧3'),
                           ('二代月石之斧塔纳托斯形态 死神斧是啥','identity','斧3'),
                           ('二代死神牌是什么','effect','死里逃生'),
                           ('一代死神怎么送礼','bond','蜜露')]:
            with self.subTest(q=q):
                hit=retrieve(q)
                self.assertEqual(hit['intent'],kind)
                self.assertIn(part,hit['answer'])
                self.assertTrue(hit['sources'])
        for q in ('二代死神是谁','一代死神斧是哪个形态','二代死神斧消耗多少魔力'):
            self.assertFalse((retrieve(q) or {}).get('answer'),q)

    def test_numbers_need_the_requested_property(self):
        for prop in ('加多少攻速','暴击几率是多少','加多少暴击率','会减多少蓝',
                     '蓝耗多少','耗蓝是多少','消耗多少法力值','加多少移速','闪避率是多少'):
            q='二代火山打击'+prop
            self.assertFalse((retrieve(q) or {}).get('answer'),q)
        for q in ('神圣冲刺反弹的伤害是多少','一代慧冲反弹多少伤害','二代神圣冲刺的反弹弹幕每发伤害几百'):
            self.assertFalse((retrieve(q) or {}).get('answer'),q)
        for q,expected in [('二代狂野加多少攻速','25%'),('二代雪白鹿角加多少暴击率','20%'),
                           ('二代映射敲打耗蓝多少','5魔力'),('二代反射闪避率是多少','1%'),
                           ('二代神圣冲刺初始伤害是多少','25 点'),('二代神圣冲刺反弹几秒','0.175')]:
            self.assertIn(expected,retrieve(q)['answer'],q)

    def test_duo_acquisition_is_distinct_from_effect_trigger(self):
        self.assertEqual(retrieve('海上风暴怎么出')['intent'],'duo')
        self.assertIn('击退',retrieve('一代海上风暴怎么触发')['answer'])
        for q in ('一代海上风暴能触发静电释放吗','海雷双的天雷能不能触发静电释放'):
            r=retrieve(q)
            self.assertEqual(r['intent'],'effect')
            self.assertIn('心惊胆战',r['answer'])
            self.assertIn('hades1/Scripts/TraitData.lua:372-376',r['sources'])
            self.assertNotIn('每组至少拿一个',r['answer'])
        for q in ('海上风暴能触发未知祝福吗','海雷双触发频率是多少','二代海上风暴能触发静电释放吗'):
            self.assertFalse((retrieve(q) or {}).get('answer'),q)

if __name__=='__main__':unittest.main()
