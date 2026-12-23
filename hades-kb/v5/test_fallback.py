import unittest
from dusa_fallback import resolve,valid,related_cards

class LocalTests(unittest.TestCase):
    def run_case(self,q,outputs):
        steps=iter(outputs)
        return resolve(q,lambda *args:next(steps),lambda _:('',0))
    def test_unverified(self):
        self.assertEqual(self.run_case('一代神圣冲刺反弹几秒',['事实|神圣冲刺','反弹99秒','UNKNOWN'])['retrieval'],'unconfirmed')
    def test_no_evidence(self):
        r=self.run_case('哈迪斯新手总掉血怎么办',['建议','先练躲避，等对手攻击结束再反击。','可'])
        self.assertEqual(r['retrieval'],'local-advice')
        self.assertEqual(r['evidence_chars'],0)
    def test_revision(self):
        r=self.run_case('弓四怎么配祝福',['建议|弓四','不合适的回答','改','利用特攻弹射。','可'])
        self.assertEqual(r['answer'],'【实战建议】利用特攻弹射。')
    def test_versions(self):
        rows=related_cards('关羽形态和神圣冲刺搭配怎么样',set())
        self.assertEqual({r['game'] for r in rows},{'hades1'})
        self.assertTrue({'SpearSpinTravel','AthenaRushTrait'}<={r['id'] for r in rows})
    def test_guard(self):
        self.assertFalse(valid('伤害400点','伤害40点'))
        self.assertFalse(valid('TraitData.lua',''))
        self.assertFalse(self.run_case('废弃枷锁多少钱',[])['answer'])
if __name__=='__main__':unittest.main()
