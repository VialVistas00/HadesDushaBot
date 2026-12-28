"""Action and condition rules. Never echo free OCR/ASR text to users."""
import re
# Each predicate must match its own video, not simply the weapon in another run.
RULES=[
 ('BV1j6av6yE2L','黑4',65,'第三段','松开攻击','练战衣四的攻特衔接，等第三段普攻已经起手再松开攻击，轻点特技，接回普攻。检查下一轮出拳是否被拖慢。'),
 ('BV1PtKHzKE6R','盾3',55,'反向','反向丢盾','盾三练转向时分两步。盾冲结束后顺原方向冲刺，同时朝反方向扔盾，再反向架盾。'),
 ('BV16LK3zYEzc','弓',30,'短蓄','短蓄','弓的短蓄练习先拆成出箭和下一轮蓄力。短蓄出箭接冲刺，冲刺途中就准备下一发，先把节奏练稳。'),
 ('BV16LK3zYEzc','弓',345,'暴击','暴击','比较弓的短蓄打法时，固定锤子和祝福，多测几轮。单次暴击差异会干扰结果，不能据此判断手法优劣。'),
 ('BV1T6c3euEKr','炮3',27,'换弹','狙击','炮三先练普攻、手动换弹、特攻的衔接。特攻还在冷却就保持换弹狙击节奏，别停下来等特攻。'),
 ('BV1KCykYSE5s','矛2',185,'暴雨突刺','暴雨','矛二暴雨突刺先练原地持续普攻，再用冲锋陷阵补位并强化后续攻击。优先打完整轮冲刺攻击。'),
 ('BV1KCykYSE5s','矛2',245,'完整','完整','练矛二冲刺攻击时，观察一轮是否出完再接下一轮。先稳定动作，再加快移动节奏。'),
 ('BV16ZtxeTEJs','矛4',72,'蓄力','蓄力','关刀打冥王时，先保留躲招的冲刺，再决定用单冲还是双冲蓄力。拿到雅典娜普攻后可跟着横扫移动。'),
 ('BV1GFKo6wELQ','炮3',80,'狙击','炮3','炮三狙击流先维持普攻与换弹的节奏，再利用空档插入特攻补范围伤害。')]
def techniques(bv,old,captions):
 if not old:return
 for key,w,t,anchor,signal,tip in RULES:
  if key==bv and anchor in old['tip'] and signal in captions.get(str(t),''):
   yield w,t,tip,captions[str(t)]
def patterns(rows):
 # An interaction is only a conditional suggestion. The two source terms
 # must be present independently; no conclusion about an actual pick.
 for p,t,r in rows:
  text=r['scene']+' '+r['tip']
  if '猎人标记' in text and '暴击' in text:
   yield p,t,'猎人标记','猎人标记在暴击后标记附近的其他敌人。面对多目标时可以观察标记转移，不要按单体持续增益理解。'
  if '神圣盾卫' in text and '反弹' in text:
   yield p,t,'神圣盾卫','受击反弹与主动反弹要分开练。神圣盾卫要先受伤才触发，不能当作主动格挡。'
  if '无边神力' in text and '求援' in text:
   yield p,t,'无边神力','无边神力的增伤需要先求援，考虑在有输出窗口时再开求援。'
  if '冷风冲刺' in text and '冷冻' in text:
   yield p,t,'冷风冲刺','冷风冲刺向前施加冷冻，练习时让冲刺方向对准希望减速的目标。'
