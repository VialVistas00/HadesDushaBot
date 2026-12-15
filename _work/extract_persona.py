# -*- coding: utf-8 -*-
"""抽取 agent.cordis.yml 里的 persona.prefix，单独存成 persona.txt 供 VM 侧注入。"""
import sys, yaml
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

p = r'D:\数据文件\项目\Hades杜莎bot\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
d = yaml.safe_load(open(p, encoding='utf-8'))
pre = next(i for i in d if i.get('id') == 'persona')['config']['prefix']
out = r'D:\数据文件\项目\Hades杜莎bot\_work\persona.txt'
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write(pre.rstrip('\n') + '\n')
print('写出', out, len(pre), '字符', len(pre.splitlines()), '行')
