"""Run only the pure V5 audit metadata helper on temporary files."""
import ast
import json
from pathlib import Path
import tempfile
import unittest

class AliasHistory(unittest.TestCase):
    def test_deferred_labels_are_scoped_and_survive_two_rebuilds(self):
        path=Path(__file__).resolve().parents[2]/'hades-kb/v5/expand_kb.py'
        tree=ast.parse(path.read_text('utf-8-sig'))
        tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='retain_deferred_aliases']
        env=dict(json=json)
        exec(compile(tree,'metadata','exec'),env)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            old=dict(game='hades2',id='ClearRootBoon',names=['碎冰重击','旧称'],answer='private')
            data=[old,dict(old,game='hades1',names=['错代']),dict(old,id='Other',names=['错误别名'])]
            (root/'cards.json').write_text(json.dumps(data),'utf8')
            for _ in range(2):
                report=[dict(game='hades2',id='ClearRootBoon',name='碎冰重击',status='deferred')]
                env['retain_deferred_aliases'](root,report,[])
                self.assertEqual(report[0]['aliases'],['旧称'])
                self.assertNotIn('private',str(report))
                (root/'cards.json').write_text('[]','utf8')
                (root/'dynamic_audit.json').write_text(json.dumps(report),'utf8')
