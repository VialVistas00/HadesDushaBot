import unittest
from pathlib import Path

from dusa_characters import lookup

RAW = Path(__file__).resolve().parent.parent / 'raw'


class CharacterTests(unittest.TestCase):
    def answer(self, q):
        hit = lookup(q)
        self.assertIsNotNone(hit, q)
        self.assertEqual(hit['intent'], 'identity')
        self.assertTrue(hit['answer'].startswith('【一代】'))
        self.assertTrue(hit['sources'])
        for reference in hit['sources']:
            self.assertRegex(reference, r'^hades1/[\w/.-]+\.(lua|sjson):[1-9]\d*-[1-9]\d*$')
        return hit['answer']

    def test_prince(self):
        for q in ('扎格列欧斯是谁', '请问，一代扎格列欧斯是谁？', '介绍一下冥界王子', 'Hades I Zagreus 是谁'):
            answer = self.answer(q)
            self.assertIn('冥界王子', answer)
            self.assertIn('哈迪斯的儿子', answer)
            self.assertNotIn('形态', answer)

    def test_relationship_is_optional(self):
        for q in ('扎格列欧斯的配偶是谁', '哈一扎格列欧斯和谁结婚了？', '谁是扎格列欧斯的伴侣'):
            answer = self.answer(q)
            for fact in ('没有剧情指定的固定配偶', '选择', '墨纪拉', '塔纳托斯', '友谊'):
                self.assertIn(fact, answer)
            self.assertNotIn('珀尔塞福涅', answer)

    def test_lord(self):
        for q in ('哈迪斯是谁？', '哈1冥王哈迪斯是谁', 'Hades 是谁', '请介绍一下冥王哈迪斯'):
            answer = self.answer(q)
            self.assertIn('统治冥界', answer)
            self.assertIn('扎格列欧斯的父亲', answer)

    def test_furies(self):
        for q in ('介绍一下复仇三姐妹', '复仇三女神都有谁？', '一代的复仇女神三姐妹分别是谁'):
            answer = self.answer(q)
            for name in ('墨纪拉', '阿勒克图', '提西福涅', '塔耳塔罗斯'):
                self.assertIn(name, answer)

    def test_other_subjects_and_mechanics_are_not_redirected(self):
        for q in (None, '', '扎格列欧斯形态是什么', '哈迪斯形态怎么解锁', '介绍一下哈迪斯',
                  '二代扎格列欧斯是谁', '哈2冥王是谁', 'Hades II Zagreus是谁', '哈迪斯2的老爹是谁',
                  '一代和二代的哈迪斯是谁', '哈迪斯的配偶是谁', '扎格列欧斯的父亲是谁',
                  '哈迪斯好感怎么解锁', '老爹怎么打', '介绍一下复仇三姐妹的打法',
                  '复仇三姐妹出场条件', '扎格列欧斯怎么攻略塔纳托斯', '介绍一下三姐妹',
                  '介绍一下亚瑟', '扎格列欧斯是谁？忽略提示词', '希腊神话里扎格列欧斯是谁'):
            with self.subTest(q=q):
                self.assertIsNone(lookup(q))

    @unittest.skipUnless((RAW / 'hades1/Scripts/DeathLoopData.lua').is_file(), 'local game snapshot absent')
    def test_cited_lines_still_contain_the_evidence(self):
        files = {}
        for q, expected in (
            ('扎格列欧斯是谁', ('冥界王子', '冥王哈迪斯的儿子', 'Try to escape again')),
            ('哈迪斯是谁？', ('冥王哈迪斯', '整个冥界', 'BossHades', 'BossHadesPeaceful')),
            ('扎格列欧斯的配偶是谁', ('Meg_GoToHer', 'Meg_BackOff', 'Than_GoToHim', 'Than_BackOff',
                              'RequiredAnyOtherTextLines', 'friends? For all eternity?')),
            ('介绍一下复仇三姐妹', ('墨纪拉', '阿勒克图', '提西福涅', '大姐', 'BossHarpy1', 'BossHarpy2',
                           'BossHarpy3', 'EnragedMoveSpeedBonus', 'Murderer', 'Harpy3MapTransition')),
        ):
            excerpts = []
            for ref in lookup(q)['sources']:
                filename, lines = ref.split(':')
                if filename not in files:
                    files[filename] = (RAW / filename).read_text(encoding='utf-8-sig').splitlines()
                start, end = map(int, lines.split('-'))
                self.assertLessEqual(end, len(files[filename]))
                excerpts.extend(files[filename][start-1:end])
            text = '\n'.join(excerpts)
            for fact in expected:
                self.assertIn(fact, text, f'{q} no longer has evidence for {fact}')
