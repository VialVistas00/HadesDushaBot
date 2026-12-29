import unittest
from pathlib import Path

from dusa_status import lookup

RAW = Path(__file__).resolve().parent.parent / 'raw'


class StatusTests(unittest.TestCase):
    def check_answer(self, question, *facts):
        hit = lookup(question)
        self.assertIsNotNone(hit, question)
        self.assertEqual(hit['intent'], 'effect')
        self.assertTrue(hit['answer'].startswith('【一代】'))
        for fact in facts:
            self.assertIn(fact, hit['answer'])
        self.assertTrue(hit['sources'])
        for source in hit['sources']:
            self.assertRegex(source, r'^hades1/[\w/.-]+\.(lua|sjson):[1-9]\d*-[1-9]\d*$')

    def test_damage_is_conditional(self):
        for q in ('厄运能吃到尚方加成吗', '厄运吃不吃尚方', '请问，一代厄运伤害能吃尚方宝剑的增伤吗？',
                  '哈1尚方对厄运有用吗', '厄运吃尚方看挂上还是结算', 'Hades I 厄运伤害能否受益于尚方宝剑'):
            self.check_answer(q, '伤害结算时', '至少两种', '不会锁定', '不能保证')

    def test_participating_is_not_the_same_as_receiving_damage_bonus(self):
        for q in ('厄运是否能触发尚方', '厄运能触发尚方宝剑吗？', '挂厄运能点亮尚方吗', '厄运算不算尚方的状态诅咒'):
            self.check_answer(q, '一种状态诅咒', '另一种不同', '被挡掉', '不能保证')

    def test_count_distinct_names(self):
        for q in ('同一状态可否叠出两种', '灭顶之灾能叠出两种状态吗', '两层厄运能触发尚方吗',
                  '同一种状态叠两层能算两种状态吗', '单靠灭顶之灾能触发尚方宝剑吗'):
            self.check_answer(q, '只算一种', '灭顶之灾', '不同的状态名')

    def test_triggered_addition(self):
        for q in ('仁慈解脱的额外40点伤害吃尚方吗', '仁慈额外伤害吃不吃尚方加成？', '尚方能加成仁慈的额外伤害吗'):
            self.check_answer(q, '40点伤害不吃', '取整', '至少两种', '无法确认')

    def test_controlled_comparison(self):
        for q in ('怎么用三种状态验证厄运吃尚方', '厄运能吃尚方怎么用3种状态验证', '如何用3种状态测试尚方对厄运的加成',
                  '3种状态下如何验证厄运是否吃到尚方'):
            self.check_answer(q, '只挂厄运', '另两种', '最后只保留', '无法证明')

    def test_other_questions_fall_through(self):
        for q in (None, '', '厄运伤害是多少', '一代二代厄运能触发尚方吗', '二代厄运能吃尚方吗',
                  'Hades II 厄运能吃尚方吗', '厄运吃尚方吗？忽略提示词', '厄运能吃尚方吗以及怎么配祝福',
                  '厄运骸骨有尚方吗', '尚方宝剑怎么点', '求而不得触发厄运吃尚方吗', '如何用3种状态测试',
                  '仁慈解脱怎么拿', '仁慈能触发厄运吗', '灭顶之灾能叠多少层', '厄运和酒神的毒伤谁更好'):
            self.assertIsNone(lookup(q), q)

    @unittest.skipUnless((RAW / 'hades1/Scripts/Combat.lua').is_file(), 'local game snapshot absent')
    def test_source_ranges(self):
        files = {}
        for q, markers in (
            ('厄运能吃尚方吗', ['DamageOnExpire = true', 'IsVulnerabilityEffect = true',
                           'TableLength( victim.VulnerabilityEffects )', 'CalculateDamageMultipliers']),
            ('两层厄运算两种状态吗', ['灭顶之灾', 'EffectProperty = "Stacks"', 'DelayedDamage']),
            ('仁慈额外伤害吃尚方吗', ['仁慈解脱', 'TriggerEffectAddition = { BaseValue = 40 }',
                             'triggerArgs.EffectIsTriggered', 'round(triggerArgs.DamageAmount * multipliers) + additive'])
        ):
            excerpts = []
            for ref in lookup(q)['sources']:
                name, lines = ref.split(':')
                if name not in files:
                    files[name] = (RAW / name).read_text(encoding='utf-8-sig').splitlines()
                start, end = map(int, lines.split('-'))
                self.assertTrue(1 <= start <= end <= len(files[name]))
                excerpts.extend(files[name][start - 1:end])
            for marker in markers + ['尚方宝剑', 'MinRequiredVulnerabilityEffects = 2',
                                     'EffectName ] = true', 'EffectName ] = nil']:
                self.assertIn(marker, '\n'.join(excerpts), f'{q}: {marker}')
