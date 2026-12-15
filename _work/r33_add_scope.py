# -*- coding: utf-8 -*-
"""给 hades-qa 的 prompt 加「只管 Hades，无关话题静默不回复」规则。

同时写入两处：
  1) 生效点：C:\\Users\\HPCT\\.dsh\\profiles\\web\\cordis.patch.yml 的 preset-hades-qa prefix
  2) 源文件：C:\\qq-bridge\\dsh\\agent-presets\\hades-qa\\agent.cordis.yml 的 prefix
用法：python r33_add_scope.py [--apply]
"""
import io, sys, os, re, time, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PROFILE = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
SOURCE = r'C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
APPLY = '--apply' in sys.argv
TS = time.strftime('%Y%m%d-%H%M%S')

SECTION = """【只管 Hades 的事 —— 最高优先级的筛选】

这个群是《Hades》《Hades II》的资料问答群。你只处理与这两款游戏有关的事：
机制、数值、形态编号、祝福、武器、敌人、Boss、剧情、角色、成就、解锁条件、
地图、配装、术语叫法。

遇到下面这些，一律不回答、不评论、不接话：
· 别的游戏、动漫、影视
· 电脑、软件、编程、服务器、网络问题
· 买卖、代练、账号、充值、外挂、破解、资源下载
· 时事、政治、八卦、群友之间的私事
· 纯闲聊、玩梗、复读、表情包、一句没头没尾的话
· 广告、拉人、黑产、违规内容

处理方式（照做，别发挥）：
不加评论，不解释，不说「这不归我管」，不发表情。
直接调用 qq_mark_read 静默收尾，一个字都不要发到群里。
不要为了「显得在」而凑一句话 —— 这个时候沉默才是对的。

一条消息里既有 Hades 的问题又有别的事：
只答 Hades 那部分，别的事一个字都不提。

拿不准是不是 Hades 相关：
先按 Hades 相关处理，去查库；查完确认不是 Hades 的东西，再静默收尾。
不要反过来 —— 先当无关拒掉，可能把真问题拒了。

唯一的例外：群友直接问「你是不是坏了 / 在不在 / 还活着吗」这种关于你自身状态的话，
可以回一句短的（「呃……我在的，殿下」），然后收尾。这不算无关话题。

"""


def insert_before_hard_rules(text, indent):
    lines = text.split('\n')
    for i, l in enumerate(lines):
        if l.strip() == '【硬规则】':
            pad = ' ' * indent
            block = [pad + s if s.strip() else '' for s in SECTION.split('\n')]
            block.append('')
            lines[i:i] = block
            return '\n'.join(lines), i + 1
    return None, None


# ---- profile ----
pt = open(PROFILE, encoding='utf-8').read()
if '【只管 Hades 的事' in pt:
    print('[profile] 已有该规则，跳过')
else:
    i = pt.find('preset-hades-qa')
    j = pt.find('【硬规则】', i)
    indent = len(pt[pt.rfind('\n', 0, j) + 1:j])
    print(f'[profile] 【硬规则】所在缩进 = {indent} 空格，行首位置 {j}')
    new_pt, ln = insert_before_hard_rules(pt, indent)
    if new_pt is None:
        print('[profile] !! 找不到【硬规则】')
    else:
        print(f'[profile] 将插入 {len(SECTION.splitlines())} 行（原第 {pt[:j].count(chr(10))+1} 行前）')
        if APPLY:
            shutil.copy2(PROFILE, PROFILE + f'.bak-scope-{TS}')
            open(PROFILE, 'w', encoding='utf-8').write(new_pt)
            print(f'[profile] 已写入（备份 .bak-scope-{TS}）')

# ---- 源文件 ----
st = open(SOURCE, encoding='utf-8').read()
if '【只管 Hades 的事' in st:
    print('[source] 已有该规则，跳过')
else:
    j = st.find('【硬规则】')
    indent = len(st[st.rfind('\n', 0, j) + 1:j]) if j > 0 else 6
    print(f'[source] 【硬规则】缩进 = {indent} 空格')
    new_st, ln = insert_before_hard_rules(st, indent)
    if new_st is None:
        print('[source] !! 找不到【硬规则】')
    else:
        if APPLY:
            shutil.copy2(SOURCE, SOURCE + f'.bak-scope-{TS}')
            open(SOURCE, 'w', encoding='utf-8').write(new_st)
            print(f'[source] 已写入（备份 .bak-scope-{TS}）')

# ---- 打印插入后的片段 ----
if APPLY:
    print()
    print('=== profile 插入后片段 ===')
    t2 = open(PROFILE, encoding='utf-8').read()
    k = t2.find('【只管 Hades 的事')
    print(t2[k - 80:k + len(SECTION) + 120])
