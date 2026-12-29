import unittest
from pathlib import Path

from dusa_story import lookup

RAW = Path(__file__).resolve().parent.parent / 'raw'


class StoryTests(unittest.TestCase):
    def card(self, q):
        result = lookup(q)
        self.assertIsNotNone(result, q)
        self.assertEqual(result['intent'], 'unlock')
        self.assertTrue(result['answer'].startswith('【二代】'))
        self.assertTrue(result['sources'])
        for ref in result['sources']:
            self.assertRegex(ref, r'^hades2/[\w/.-]+\.(lua|sjson):[1-9]\d*-[1-9]\d*$')
        return result

    def test_story(self):
        for q in ('怎么在剧情上真正击败提丰', '哈2如何永久消灭堤丰？', 'Hades II 怎样彻底打败提丰', '二代提丰怎么才能不再复活'):
            text = self.card(q)['answer']
            self.assertRegex(text, '先施展「魔物解离」.*再上地表')
            self.assertIn('1 份玄象砂、4 颗虚空之眼和 1 件吉加罗斯', text)
            self.assertIn('7 份玄象砂和 1 份熵', text)
            self.assertIn('主线结局后地表重新开放', text)

    def test_formula(self):
        for q in ('魔物解离怎么解锁', '大锅里的魔物解离一直没出现', '魔物解离配方的前置条件是什么'):
            text = self.card(q)['answer']
            for detail in ('扎格列欧斯第 2 次', '宙斯第 2 次', '战利品', '提丰或克洛诺斯', '赫卡忒'):
                self.assertIn(detail, text)

    def test_spear(self):
        for q in ('吉加罗斯怎么拿', '魔物解离就缺吉加罗斯', '吉加罗斯在什么地方获取', '吉加罗斯在哪里？'):
            text = self.card(q)['answer']
            self.assertRegex(text, '卧室.*床.*取走.*照镜子')
            self.assertNotIn('第 8 次', text)

    def test_not_a_general_typhon_or_surface_answer(self):
        for q in (None, '', '地表提丰怎么打', '二代地表堤丰怎么打', '怎么击败提丰',
                  '打完提丰地表还会掉血吗', '剧情击败提丰后地表为什么又封锁了', '彻底击杀提丰后怎么再开地表',
                  '提丰剧情上怎么打才能躲开招式', '哈一如何永久杀死提丰', 'Hades I 怎么真正击败提丰',
                  '如何使用吉加罗斯', '魔物解离有什么效果', '为什么提丰又锁了地表', '一代和二代提丰如何真正击败'):
            with self.subTest(q=q):
                self.assertIsNone(lookup(q))

    @unittest.skipUnless((RAW / 'hades2/Scripts/WorldUpgradeData.lua').is_file(), 'local snapshot absent')
    def test_story_sources(self):
        files = {}
        for q, checks in (
            ('怎么在剧情上真正击败提丰', (
                'MixerIBoss = 1,', 'MixerQBoss = 4,', 'HadesSpearPoints = 1,', 'WorldUpgradeStormStop',
                'CheckTyphonReward', 'GameState.TyphonDefeatedWithStormStop = true', 'IsDreamRun',
                'SurfaceRouteLockedByTyphonKill', 'GameState.ReachedTrueEnding = true',
                'MixerIBoss = 7,', 'MixerMythic = 1,', '魔物解离', '时间消逝', '虚空之眼', '玄象砂', '熵')),
            ('魔物解离怎么解锁', (
                'HecateAboutStormStop01', 'ZagreusPastMeeting02', 'ZeusPalaceMeeting02',
                'HasAny = { "Q_Boss01", "Q_Boss02", "I_Boss01" }',
                'HasAny = { "HecateAboutTyphonFight03", "HecateAboutTyphonFight03_B" }')),
            ('吉加罗斯怎么拿', (
                'ZagreusPastMeeting04_3', 'ZagreusPastMeeting05', '把吉加罗斯留在你的卧室里',
                'DreamBedPresentation', 'MirrorOnPresentation()', 'UseableOn({ Id = gigarosId })',
                'NightMirror01', 'UseHadesSpearPresentation', 'HadesSpearPoints')),
        ):
            fragments = []
            for ref in self.card(q)['sources']:
                path, span = ref.split(':')
                if path not in files:
                    files[path] = (RAW / path).read_text(encoding='utf-8-sig').splitlines()
                start, end = map(int, span.split('-'))
                self.assertLessEqual(end, len(files[path]))
                fragments.extend(files[path][start-1:end])
            excerpt = '\n'.join(fragments)
            for item in checks:
                self.assertIn(item, excerpt, f'{q} no longer has cited evidence for {item}')
