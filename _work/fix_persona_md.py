# -*- coding: utf-8 -*-
import re, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r'D:\数据文件\项目\Hades杜莎bot\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
s = open(p, encoding='utf-8').read()

s = s.replace('不用 Markdown（** # ``` 在 QQ 上会显示成乱码）。纯文本。',
              '不用 Markdown —— 星号、井号、反引号在 QQ 上都显示成乱码。纯文本。')
s = re.sub(r'\*\*(.+?)\*\*', r'\1', s)

with open(p, 'w', encoding='utf-8', newline='\n') as f:
    f.write(s)

print('剩余星号对:', s.count('**'))
print('剩余反引号:', s.count('`'))

import yaml
d = yaml.safe_load(open(p, encoding='utf-8'))
pre = next(i for i in d if i.get('id') == 'persona')['config']['prefix']
print('YAML OK, 字符数', len(pre), '行数', len(pre.splitlines()))
