# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r'D:\数据文件\项目\Hades杜莎bot\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
s = open(p, encoding='utf-8').read()
s = s.replace('`（出处：Hades II · WeaponLob）`', '（出处：Hades II · WeaponLob）')
s = s.replace('`（出处：Hades II Scripts/EffectLogic.lua:142）`', '（出处：Hades II Scripts/EffectLogic.lua:142）')
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('剩余反引号:', s.count('`'), '(第 1 行的注释里还有 2 个，无妨)')

import yaml, re
d = yaml.safe_load(open(p, encoding='utf-8'))
pre = next(i for i in d if i.get('id') == 'persona')['config']['prefix']
# 检查渲染后的正文里是否还有 Markdown 残留
body = pre
print('正文反引号:', body.count('`'), ' 正文星号对:', body.count('**'))
print('字符数', len(body), '行数', len(body.splitlines()))
