# -*- coding: utf-8 -*-
import sys, time
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb')
import os
os.environ['PYTHONIOENCODING'] = 'utf-8'

import kb
k = kb.KB()
k._retrieve('预热', limit=1)
print('status:', kb.hybrid_status())
print()

for q in ['银颅特殊怎么用', 'Boss房间 伴偶 不能召唤 禁用', '双重祝福',
          '盾3特攻的伤害', '杖1特攻打特效还是物理', '关羽形态 怎么解锁']:
    t = time.time()
    r = k._retrieve(q, limit=3)
    dt = (time.time() - t) * 1000
    print(f'[{dt:5.0f}ms] {q}')
    for s in r[:3]:
        print(f'    {s["game"]:7s} {s["eid"]:32s} {s["lang"]:6s} | {s["text"][:60]}')
    print()
