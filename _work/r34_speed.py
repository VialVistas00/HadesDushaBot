# -*- coding: utf-8 -*-
"""加「快」这条规则：限制查资料步数，90 秒内必须出声。"""
import io, sys, os, re, time, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PROFILE = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
SOURCE = r'C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
TS = time.strftime('%Y%m%d-%H%M%S')

SECTION = """【快 —— 群友在等】

一个问题最多这样走：

1. hades_recipe 查一次，用群友的叫法（俗称、编号、英文名都试）
2. 没中就 hades_search 查一次
3. 还没中，hades_source 最多钻两次
4. 到这儿就必须开口 —— 哪怕只是「我查到哪一步了，还差什么，接着怎么查」

一次问答拖过 90 秒，群友就当你掉线了。
曾经为了一个物品的掉落，连翻十几次源码，两分半才出声 —— 那不是勤奋，是失职。
查资料是为了说话，不是为了查完。

"""


def add_before(text, anchor, indent):
    lines = text.split('\n')
    for i, l in enumerate(lines):
        if l.strip() == anchor:
            pad = ' ' * indent
            block = [pad + s if s.strip() else '' for s in SECTION.split('\n')]
            block.append('')
            lines[i:i] = block
            return '\n'.join(lines)
    return None


for path, label in ((PROFILE, 'profile'), (SOURCE, 'source')):
    t = open(path, encoding='utf-8').read()
    if '【快 —— 群友在等】' in t:
        print(f'[{label}] 已有，跳过')
        continue
    j = t.find('【硬规则】')
    if j < 0:
        print(f'[{label}] 找不到【硬规则】')
        continue
    indent = len(t[t.rfind('\n', 0, j) + 1:j])
    new = add_before(t, '【硬规则】', indent)
    if not new:
        print(f'[{label}] 插入失败')
        continue
    shutil.copy2(path, path + f'.bak-speed-{TS}')
    open(path, 'w', encoding='utf-8').write(new)
    print(f'[{label}] 已插入【快】段（缩进 {indent}，备份 .bak-speed-{TS}）')

t2 = open(PROFILE, encoding='utf-8').read()
k = t2.find('【快 —— 群友在等】')
print()
print('=== 插入后片段 ===')
print(t2[k:k + len(SECTION) + 120])
