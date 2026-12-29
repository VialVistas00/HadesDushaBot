import unittest
from dusa_fallback import parse_rewrite

class RewriteTests(unittest.TestCase):
    def test_four_terms(self):
        self.assertEqual(parse_rewrite('弓四打老爹用战冲还是海冲','建议｜弓四｜老爹｜战冲｜海冲'),
                         (True,{'弓四','老爹','战冲','海冲'}))

    def test_untrusted(self):
        self.assertEqual(parse_rewrite('战冲一跳多少','事实：神圣冲刺，战冲，弓四'),(False,{'战冲'}))
        self.assertEqual(parse_rewrite('战冲一跳多少',None),(False,set()))
