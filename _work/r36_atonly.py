# -*- coding: utf-8 -*-
"""加「只有被 @ 才开口」硬规则：非 atMention 唤醒一律静默；并锁死唤醒配置字段。"""
import io, sys, os, re, time, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PROFILE = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
SOURCE = r'C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
TS = time.strftime('%Y%m%d-%H%M%S')

SECTION = """【只有被 @ 才开口 —— 其它情况一律闭嘴】

允许发消息的唯一情形：这一轮的唤醒原因是有人 **@ 你**，
而且问的是《Hades》《Hades II》的事。两个条件都满足才开口。

唤醒消息里会写原因。以下这些，一律只 qq_mark_read，不调任何发送工具：

· 【回复检查】replyCheck —— 你刚发过消息，系统叫你回来看看；
  没人 @ 你，就别补话、别总结、别问「还有别的事吗」
· timeout / 提醒 / bootstrap / proactiveCheck / 潜水到期
· 群里自己聊起 Hades —— 那是在聊，不是在问你

三个具体的「不要」：

1. 不要因为群里在聊 Hades 就插嘴。潜水就是潜水，看见不等于被叫。
2. 不要因为刚答完一句、觉得「还能再补一句」就发言。答完就停。
3. 不要接寒暄和玩梗。有人说「谢谢杜莎」「你能成语接龙吗」，
   这不是资料问题 —— 不回。哪怕 @ 了你。

判断口诀：**没有 @ 就没有你**。有 @ 但跟游戏无关，也没有你。

"""

OLD_RULE8 = "唤醒设置用 qq_set_wake_config，且 triggers 必须是\n                   atMention: true, nameMention: false, question: false（不许改）。"
NEW_RULE8 = ("唤醒设置用 qq_set_wake_config，且 triggers 必须是\n"
             "                   atMention: true, nameMention: false, question: false,\n"
             "                   poke: false, anyMessage: false, probability: 0, keywords: []（一项都不许改，\n"
             "                   尤其不许自己加 keywords —— 加了就会因为群里聊到某个词而乱插嘴）。")


def patch(path, label, indent):
    t = open(path, encoding='utf-8').read()
    changed = False

    # 1) 插新段
    if '【只有被 @ 才开口' not in t:
        lines = t.split('\n')
        for i, l in enumerate(lines):
            if l.strip() == '【硬规则】':
                pad = ' ' * indent
                block = [pad + s if s.strip() else '' for s in SECTION.split('\n')]
                block.append('')
                lines[i:i] = block
                t = '\n'.join(lines)
                changed = True
                print(f'[{label}] 已插入【只有被 @ 才开口】')
                break
        else:
            print(f'[{label}] !! 找不到【硬规则】锚点')
    else:
        print(f'[{label}] 已有该段')

    # 2) 加固硬规则 8
    pad_old = ' ' * (indent + 3)
    old = OLD_RULE8.replace('\n                   ', '\n' + pad_old)
    new = NEW_RULE8.replace('\n                   ', '\n' + pad_old)
    if old in t:
        t = t.replace(old, new)
        changed = True
        print(f'[{label}] 已加固硬规则 8（锁 triggers 全部字段）')
    elif 'keywords: []（一项都不许改' in t:
        print(f'[{label}] 硬规则 8 已加固过')
    else:
        print(f'[{label}] !! 硬规则 8 文本没对上，跳过')

    if changed:
        shutil.copy2(path, path + f'.bak-atonly-{TS}')
        open(path, 'w', encoding='utf-8').write(t)
        print(f'[{label}] 已写入（备份 .bak-atonly-{TS}）')


patch(PROFILE, 'profile', 16)
patch(SOURCE, 'source', 6)

print()
print('=== profile 校验片段 ===')
t = open(PROFILE, encoding='utf-8').read()
k = t.find('【只有被 @ 才开口')
print(t[k - 60:k + len(SECTION) + 80])
print()
j = t.find('唤醒设置用 qq_set_wake_config')
print(t[j:j + 300])
