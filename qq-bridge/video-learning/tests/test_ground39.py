"""Offline controls for evidence submitted to the proposal review queue."""
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace as Box
import unittest
from unittest.mock import patch

SRC=Path(__file__).resolve().parents[1]/'state/v39'

def load(name):
    spec=importlib.util.spec_from_file_location(name,SRC/(name+'.py'))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class Evidence(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(sys.modules,psutil=Box(),worker=Box(
            D=SRC,UID=42,read=None,save=None,busy=None,local=None)))
        sys.modules['mine39']=load('mine39')
        self.g=load('ground39')
        self.action='先架盾挡住飞弹'
        self.alt='如果没有慧冲就保留冲刺躲近战'
        self.risk='不要贴身硬扛'
        self.line='，'.join([self.action,self.alt,self.risk])
        self.src=dict(title='盾3慧特教学',desc=self.line+'。',bv='new')
        self.draft=dict(fields={'怎么打':'架盾和冲刺'},clips=[[1,15,'先架盾挡飞弹，没拿到慧冲就保留冲刺躲近战','speech']])
        self.result=dict(action=self.action,fallback=self.alt,risk=self.risk,evidence=self.line)
        self.prompts=[]

    def propose(self,**changes):
        def ask(prompt):
            self.prompts.append(prompt)
            return self.result|changes
        return self.g.propose(self.src,self.draft,ask)

    def test_question_guess_or_standalone_title_never_propose(self):
        for text in (self.line+'？','能不能'+self.line,'我猜'+self.line,'不建议'+self.line,''):
            with self.subTest(text=text):
                self.src.update(title=self.line,desc=text)
                self.assertIsNone(self.propose())

    def test_no_dropped_condition_or_invented_risk(self):
        for patch in [dict(fallback='保留冲刺躲近战'),dict(fallback='改用雷特补伤害'),
                      dict(risk='可以贴身硬扛'),dict(risk=''),dict(action='架盾后冲刺'),
                      dict(evidence=self.line.split('，不要')[0]),dict(action=[self.action])]:
            with self.subTest(change=patch):self.assertIsNone(self.propose(**patch))

    def test_no_borrowing_from_other_sentences_or_model_fields(self):
        self.src['desc']=self.action+'。'+self.alt
        self.assertIsNone(self.propose(evidence=self.src['desc'],risk=''))
        self.src['desc']=self.line
        self.draft['clips']=[[1,3,'先架盾挡住飞弹'],[1,8,'保留冲刺躲近战']]
        self.assertIsNone(self.propose())

    def test_explicit_answer_keeps_limitation_and_ignores_question(self):
        self.src['desc']='可以直接横扫吗？'+self.line+'。'
        self.assertEqual(self.propose(),self.result)
        self.assertNotIn('横扫吗',self.prompts[0])

    def test_support_needs_same_description_sentence_and_clip(self):
        self.draft['clips']=[[1,15,'先架盾再保留冲刺','speech']]
        profile=dict(weapon='盾3',topic='盾三慧特',bv='old',parts=[self.action,self.alt])
        def match():return self.g.corroborate(self.src,self.draft,[profile],{})
        self.src['desc']='架盾再冲刺？'
        self.assertIsNone(match())
        self.src['desc']='架盾挡住飞弹。保留冲刺躲近战。'
        self.assertIsNone(match())
        self.src['desc']='先架盾再保留冲刺。'
        # Two unrelated profile fields cannot establish a sequence.
        self.assertIsNone(match())
        profile['parts'].append('先架盾再保留冲刺')
        self.assertIsNotNone(match())
        self.draft['clips']=[]
        self.assertIsNone(match())
    def test_conditional_fallback_keeps_its_internal_comma(self):
        fallback='如果没有慧冲，就保留冲刺躲近战'
        sentence='，'.join([self.action,fallback,self.risk])
        self.src['desc']=sentence
        self.assertEqual(self.propose(evidence=sentence,fallback=fallback)['fallback'],fallback)
        self.assertIsNone(self.propose(evidence=sentence,fallback='就保留冲刺躲近战'))

    def test_condition_keyword_is_not_itself_an_alternative(self):
        self.draft['clips']=[[1,1,'先架盾配合慧冲挡飞弹']]
        self.assertIsNone(self.propose())

    def test_hidden_sixth_clip_cannot_support_a_model_proposal(self):
        self.draft['clips']=[[1,i,'先蓄力再横扫'] for i in range(5)]+self.draft['clips']
        self.assertIsNone(self.propose())
    def test_support_requires_same_player_sequence(self):
        self.src['desc']='先架盾再冲刺。'
        self.draft['clips']=[[1,15,'先架盾再冲刺','speech']]
        profile=dict(weapon='盾3',topic='盾三慧特',bv='old',parts=['玩家架盾后接冲刺'])
        def match():return self.g.corroborate(self.src,self.draft,[profile],{})
        self.assertIsNotNone(match())
        for clip in ['先架盾再保留冲刺','冲刺后再架盾','先架盾再普攻再冲刺','架盾和冲刺都重要','敌人先架盾再冲刺',
                     '不应该架盾再冲刺','架盾再冲刺攻击','架盾再冲刺。不要架盾再冲刺。']:
            with self.subTest(clip=clip):
                self.draft['clips']=[[1,0,clip]]
                self.assertIsNone(match())
        self.draft['clips']=[[1,0,'先架盾再冲刺']]
        for parts in [['冲刺后架盾'],['不要先架盾再冲刺'],['架盾挡飞弹','冲刺躲近战'],['怪物架盾再冲刺']]:
            with self.subTest(parts=parts):
                profile['parts']=parts
                self.assertIsNone(match())

    def test_proposal_does_not_reverse_or_skip_actions(self):
        for phrase in ['先冲刺再架盾','先架盾再收盾再冲刺','敌人架盾再冲刺','先架盾再冲刺攻击',
                       '架盾再冲刺。不能架盾再冲刺。']:
            with self.subTest(phrase=phrase):
                self.draft['clips']=[[1,0,phrase]]
                self.assertIsNone(self.propose())
        self.draft['clips']=[[1,0,'先架盾随后保留冲刺']]
        self.assertIsNone(self.propose())
        self.draft['clips']=[[1,0,'先架盾，缺少神圣冲刺时就保留冲刺躲近战']]
        self.assertEqual(self.propose(),self.result)

    def test_multistep_action_needs_the_whole_chain(self):
        action='先架盾再收盾'
        self.src['desc']=action+'，'+self.alt
        def result():return self.propose(action=action,evidence=self.src['desc'],risk='')
        self.assertIsNone(result())
        self.draft['clips']=[[1,0,'先架盾再收盾再冲刺']]
        self.assertIsNone(result())
        self.draft['clips']=[[1,0,'先架盾再收盾，没有慧冲就保留冲刺躲近战']]
        self.assertIsNotNone(result())

    def test_branch_requires_same_missing_component_and_response(self):
        for text in ['先架盾再保留冲刺','先架盾，没拿到慧大就保留冲刺躲近战',
                     '先架盾，拿到慧冲就保留冲刺躲近战','先架盾，没有慧冲就不要保留冲刺',
                     '先架盾，没有慧冲就消耗冲刺贴身','先架盾，没有慧冲就冲刺攻击',
                     '先架盾，并不是没有慧冲就保留冲刺','先架盾。没有慧冲就保留冲刺',
                     '先架盾，没拿到慧冲就保留冲刺吗','先架盾，缺慧冲就先收盾再冲刺']:
            with self.subTest(text=text):
                self.draft['clips']=[[1,0,text]]
                self.assertIsNone(self.propose())
        for text in ['先架盾，没拿到慧冲就保留冲刺躲近战','先架盾，缺慧冲时，留冲刺躲近战',
                     '玩家先架盾，如果没有神圣冲刺，就保留冲刺躲近战']:
            with self.subTest(text=text):
                self.draft['clips']=[[1,0,text]]
                self.assertEqual(self.propose(),self.result)

    def test_short_condition_in_description_and_explicit_model_skip(self):
        alt='缺慧冲时，留冲刺躲近战'
        self.src['desc']=self.action+'，'+alt
        result=self.propose(evidence=self.src['desc'],fallback=alt,risk='')
        self.assertEqual(result['fallback'],alt)
        self.prompts.clear()
        self.draft['clips']=[[1,0,'先架盾再保留冲刺']]
        self.assertIsNone(self.propose(evidence=self.src['desc'],fallback=alt,risk=''))
        self.assertEqual(self.prompts,[])

    def test_alternative_is_not_sequential_corroboration(self):
        profile=dict(weapon='盾3',topic='盾三慧特',bv='old',parts=['先架盾再冲刺'])
        self.src['desc']='先架盾再冲刺'
        self.assertIsNone(self.g.corroborate(self.src,self.draft,[profile],{}))
    def test_spoken_short_forms_preserve_item_and_action(self):
        for text,item,response in [
            ('没慧大就保留冲刺','慧大','保留冲刺'),
            ('缺慧冲先架盾挡飞弹','慧冲','先架盾挡飞弹'),
            ('没神圣冲刺先留冲刺躲近战','慧冲','先留冲刺躲近战'),
            ('没海大就保留冲刺，退到盾后等下一轮','海大','保留冲刺，退到盾后等下一轮'),
            ('没混沌乱舞也能打，先练留盾','混沌乱舞','先练留盾'),
            ('没海上风暴也能运转，优先补续航','海雷','优先补续航'),
            ('缺额外血石可补强普攻或酒神求援','额外血石','补强普攻或酒神求援'),
            ('没猎普可用混沌攻击补普攻','猎普','用混沌攻击补普攻'),
            ('没混沌乱舞时可在井里找限时特攻增益','混沌乱舞','在井里找限时特攻增益')]:
            with self.subTest(text=text):self.assertEqual(self.g.branch(text),(item,response))

    def test_no_guessing_unnamed_or_negated_conditions(self):
        for text in ['没有就先架盾挡飞弹','没拿到就用普攻补单体，优先稳命中','并不缺慧冲先架盾',
                     '并非没慧冲就先架盾','不是没有慧冲就保留冲刺','没必要先架盾再冲刺',
                     '没有慧冲也没有慧大就架盾','没慧冲也能打','没出问题就继续冲刺',
                     '没看清就先冲刺','没慧冲先冲刺吗','没慧冲先别冲刺','没冲刺完就架盾']:
            with self.subTest(text=text):self.assertIsNone(self.g.branch(text))

    def test_spoken_shortcut_is_checked_in_both_sources(self):
        for desc,clip in [('没慧大就保留冲刺','缺雅典娜之援就留冲刺'),
                          ('缺慧冲先保留冲刺','缺神圣冲刺就先保留冲刺')]:
            with self.subTest(desc=desc):
                self.src['desc']=self.action+'，'+desc
                self.draft['clips']=[[1,0,'先架盾，'+clip]]
                self.assertIsNotNone(self.propose(evidence=self.src['desc'],fallback=desc,risk=''))
    def test_reviewed_fallback_keeps_separate_warning(self):
        import json
        profiles=json.loads((SRC.parents[1]/'src/v310-profiles.json').read_text('utf-8-sig'))
        for topic,main in [('矛二暴雨','先冲刺接近目标'),('盾三盾冲','先架盾挡住飞弹')]:
            with self.subTest(topic=topic):
                self.src['title']=topic
                text=next(p['parts'][4] for p in profiles if p['topic']==topic)
                alt,risk=text.split('，')
                line=main+'，'+text
                self.src['desc']=line
                self.draft['clips']=[[1,0,line,'subtitle']]
                result=dict(action=main,fallback=alt,risk=risk,evidence=line)
                self.assertEqual(self.propose(**result),result)
                self.assertIsNone(self.propose(**(result|dict(fallback=text,risk=''))))
                self.assertIsNone(self.propose(**(result|dict(risk=''))))

    def test_clip_warning_cannot_be_silently_dropped_or_reversed(self):
        self.draft['clips']=[[1,0,self.line]]
        self.assertEqual(self.propose(),self.result)
        for warning in ['不要保留冲刺','别架盾','不要冲刺','不追收盾爆发']:
            with self.subTest(warning=warning):
                self.draft['clips']=[[1,0,self.action+'，'+self.alt+'，'+warning]]
                self.assertIsNone(self.propose())
        self.draft['clips']=[[1,0,self.action+'，没慧冲就拉开距离，别冲刺']]
        self.assertIsNone(self.propose())

    def test_a_contradictory_warning_in_both_sources_is_not_support(self):
        risk='不要保留冲刺'
        line=self.action+'，'+self.alt+'，'+risk
        self.src['desc']=line
        self.draft['clips']=[[1,0,line]]
        self.assertIsNone(self.propose(evidence=line,risk=risk))
    def test_warning_cannot_supply_missing_action_keyword(self):
        for line in ['先拉开距离，没慧冲就保留冲刺躲近战，别架盾',
                     '先架盾挡飞弹，没慧冲就拉开距离，别保留冲刺躲近战',
                     '先架盾挡飞弹，没有慧冲就别冲刺，留体力',
                     '不要架盾再冲刺']:
            with self.subTest(line=line):
                self.draft['clips']=[[1,0,line]]
                self.assertIsNone(self.propose())
        self.src['desc']='先架盾再冲刺'
        profile=dict(weapon='盾3',topic='盾三慧特',bv='old',parts=['先架盾再冲刺'])
        self.draft['clips']=[[1,0,'先架盾挡飞弹，不追冲刺伤害']]
        self.assertIsNone(self.g.corroborate(self.src,self.draft,[profile],{}))

    def test_no_warning_borrowed_from_another_sentence(self):
        self.draft['clips']=[[1,0,self.action+'，'+self.alt+'。不要冲刺。']]
        self.assertIsNone(self.propose())
        self.draft['clips']=[[1,0,self.line]]
        self.src['desc']=self.action+'，'+self.alt
        self.assertIsNone(self.propose(evidence=self.src['desc'],risk=''))
    def test_warning_before_response_preserves_condition_and_polarity(self):
        import json
        profiles=json.loads((SRC.parents[1]/'src/v310-profiles.json').read_text('utf-8-sig'))
        alt=next(p['parts'][4] for p in profiles if p['topic']=='剑二战冲')
        action='先用特攻打开暴击窗口'
        line=action+'，'+alt
        self.src.update(title='剑二战冲',desc=line+'。')
        valid=dict(action=action,fallback=alt,risk='别贪回冲',evidence=line)
        for clip in [line,'先用特攻，没拿到双刃击剑就别贪回冲，留一次冲刺撤离']:
            with self.subTest(clip=clip):
                self.draft['clips']=[[1,14,clip,'subtitle']]
                self.assertEqual(self.propose(**valid),valid)
        for change in [dict(risk=''),dict(risk='贪回冲'),dict(fallback='留一次冲刺撤离'),
                       dict(fallback='缺双刃就留一次冲刺撤离'),dict(action='先用特攻')]:
            with self.subTest(change=change):self.assertIsNone(self.propose(**(valid|change)))
        for clip in ['先用特攻，缺双刃就留一次冲刺撤离',
                     '先用特攻，缺双刃就贪回冲，留一次冲刺撤离',
                     '先用特攻，缺慧冲就别贪回冲，留一次冲刺撤离',
                     '先用特攻，缺双刃就别贪回冲，立即冲刺追击',
                     '先用特攻，缺双刃就别贪回冲。留一次冲刺撤离',
                     '先用特攻，缺双刃就留一次冲刺撤离，别贪回冲']:
            with self.subTest(clip=clip):
                self.draft['clips']=[[1,14,clip]]
                self.assertIsNone(self.propose(**valid))

    def test_leading_warning_never_supplies_positive_support(self):
        for alt in ['缺双刃就别冲刺，立即冲刺追击','缺双刃就别贪回冲，别冲刺',
                    '缺双刃就别冲刺，保持安全距离','缺双刃就别贪回冲，留冲刺，别后撤',
                    '缺双刃就别贪回冲，不冲刺撤离','缺双刃就别贪回冲，切勿冲刺撤离',
                    '缺双刃就别贪回冲，不要再用冲刺撤离']:
            with self.subTest(alt=alt):
                line=self.action+'，'+alt
                self.src['desc']=line
                self.draft['clips']=[[1,0,line]]
                self.assertIsNone(self.propose(fallback=alt,risk=alt.split('就')[1].split('，')[0],evidence=line))
    def test_contrast_keeps_only_explicit_positive_order(self):
        profile=dict(weapon='盾3',topic='盾三慧特',bv='old',parts=['先架盾再收盾'])
        self.src['desc']='不要冲刺再普攻，而要架盾再收盾'
        def match(text):
            self.draft['clips']=[[1,0,text]]
            return self.g.corroborate(self.src,self.draft,[profile],{})
        self.assertIsNotNone(match('切勿先冲刺，改为架盾再收盾'))
        for text in ['不架盾再收盾','切勿架盾再收盾','架盾再收盾是错误示范',
                     '如果没有慧冲，不要冲刺，而要架盾再收盾',
                     '不要架盾再收盾，而要架盾再收盾','怪物不是冲刺，而是架盾再收盾']:
            with self.subTest(text=text):self.assertIsNone(match(text))

    def test_alias_conflict_cannot_corroborate_itself(self):
        profile=dict(weapon='盾3',topic='盾三慧特',bv='old',parts=['先普攻再特攻'])
        self.src['desc']='先普通攻击再特殊攻击'
        for clip in ['不要先普通攻击再特殊攻击，而要先普攻再特攻',
                     '别普攻再特攻，改成普通攻击后接特殊攻击再冲刺']:
            self.draft['clips']=[[1,0,clip]]
            with self.subTest(clip=clip):self.assertIsNone(self.g.corroborate(self.src,self.draft,[profile],{}))
        self.draft['clips']=[[1,0,'普通攻击后立即接特攻']]
        self.assertIsNotNone(self.g.corroborate(self.src,self.draft,[profile],{}))

    def test_reserve_count_and_single_concept(self):
        self.assertEqual(self.g.signal('保留一次冲刺'),self.g.signal('留1次冲刺'))
        self.assertNotEqual(self.g.signal('保留一次冲刺'),self.g.signal('保留两次冲刺'))
        self.assertEqual(len(self.g.signal('保留冲刺')[0]),1)
        self.assertNotEqual(self.g.signal('架盾再保留冲刺'),self.g.signal('架盾再冲刺'))
    def test_resource_mentions_are_not_active_dashes(self):
        import json
        profiles=json.loads((SRC.parents[1]/'src/v310-profiles.json').read_text('utf-8-sig'))
        actual=[text for p in profiles for text in p['parts']
                if any(word in text for word in ('留冲刺','留一次冲刺','冲刺位','冲刺机会','冲刺增伤'))]
        self.assertGreaterEqual(len(actual),6)
        for phrase in actual+['留一段冲刺躲招','把冲刺留给躲招','冲刺次数不足','冲刺用完了','冲刺还在冷却',
                              '冲刺留着躲招','保留三次冲刺','只剩一次冲刺','给自己留两段冲刺']:
            with self.subTest(text=phrase):
                terms,order=self.g.signal(phrase)
                self.assertNotIn('冲刺',terms)
                self.assertNotIn('冲刺',order or ())
        self.assertEqual(self.g.signal('留一段冲刺'),self.g.signal('留1次冲刺'))
        self.assertEqual(self.g.signal('把冲刺留给躲招'),self.g.signal('留冲刺躲招'))
        self.assertNotEqual(self.g.signal('保留三次冲刺'),self.g.signal('保留两次冲刺'))
        self.assertEqual(self.g.signal('架盾再冲刺躲招')[1],('架盾','冲刺'))
        self.assertEqual(self.g.signal('冲刺攻击再普攻')[1],('冲刺攻击','普攻'))
    def test_dash_boon_names_and_effects_are_not_reserve_commands(self):
        for phrase in ['利刃冲刺配爱普','神圣冲刺再普攻','架盾再雷霆冲刺']:
            with self.subTest(text=phrase):
                terms,order=self.g.signal(phrase)
                self.assertNotIn('冲刺',order or ())
        self.assertEqual(self.g.signal('先冲刺留下旋风')[1],('冲刺',))
        self.assertEqual(self.g.signal('把一次冲刺留给躲招'),self.g.signal('保留一次冲刺'))
    def test_attack_stats_are_not_moves(self):
        import json
        profiles=json.loads((SRC.parents[1]/'src/v310-profiles.json').read_text('utf-8-sig'))
        texts=[s for p in profiles for s in p['parts']]
        for action,suffix in [('普攻','增益'),('普攻','间隙'),('普攻','节奏'),('特攻','冷却'),
                              ('特攻','直伤'),('特攻','槽'),('特攻','增伤'),('特攻','伤害')]:
            examples=[s for s in texts if action+suffix in s]
            self.assertTrue(examples)
            for text in examples:
                with self.subTest(text=text):
                    terms,order=self.g.signal(text)
                    self.assertNotIn(action,terms)
                    self.assertNotIn(action,order or ())
        self.assertEqual(self.g.signal('换弹后普攻')[1],('换弹','普攻'))
        self.assertEqual(self.g.signal('先手动换弹再普通攻击')[1],('换弹','普攻'))

    def test_resource_statement_cannot_corroborate_attack_pair(self):
        self.src['desc']='先冲刺再特攻'
        profile=dict(weapon='盾3',topic='盾三慧特',bv='old',parts=['先冲刺再特攻'])
        for phrase in ('冲刺再特攻冷却','冲刺再特攻的伤害','冲刺再特攻还在冷却','冲刺再特攻槽'):
            with self.subTest(phrase=phrase):
                self.draft['clips']=[[1,0,phrase]]
                self.assertIsNone(self.g.corroborate(self.src,self.draft,[profile],{}))
    def test_automatic_reload_is_not_manual_input(self):
        for text in ['自动换弹后普攻','等自动装填再普攻','打空弹匣自动换弹后普攻','自动装弹期间特攻','换弹期间特攻']:
            with self.subTest(text=text):
                terms,order=self.g.signal(text)
                self.assertNotIn('换弹',terms)
                self.assertIsNone(order)
        self.assertEqual(self.g.signal('手动装填后普攻')[1],('换弹','普攻'))
        self.src.update(title='炮3狙击',desc='手动换弹再普攻')
        self.draft['clips']=[[1,0,'自动换弹再普攻']]
        profile=dict(weapon='炮3',topic='炮三狙击',bv='old',parts=['手动换弹再普攻'])
        self.assertIsNone(self.g.corroborate(self.src,self.draft,[profile],{}))
