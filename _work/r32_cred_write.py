# -*- coding: utf-8 -*-
"""把 INTERN_API_KEY 写进 DSH 的 credentials 存储（refs 段），并备份。"""
import io, sys, os, shutil, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KEY = 'sk-PLACEHOLDER'
P = r'C:\Users\HPCT\.dsh\.credentials.yaml'
TS = time.strftime('%Y%m%d-%H%M%S')

text = open(P, encoding='utf-8').read()
print('=== 当前 refs 段 ===')
i = text.find('refs:')
print(text[i:i + 300] if i >= 0 else '(没有 refs 段)')

if 'INTERN_API_KEY' in text:
    print('\n[跳过] 已有 INTERN_API_KEY')
else:
    shutil.copy2(P, P + f'.bak-intern-{TS}')
    if i >= 0:
        # 找 refs: 段的结束（下一个顶层键或文件尾）
        rest = text[i + len('refs:'):]
        m = re.search(r'\n(?=\S)', rest)
        end_rel = m.start() if m else len(rest)
        block = rest[:end_rel]
        # 追加一行，缩进沿用已有键
        indent = '  '
        for line in block.split('\n'):
            mm = re.match(r'^(\s+)\S', line)
            if mm:
                indent = mm.group(1)
                break
        new_block = block.rstrip('\n') + f'\n{indent}INTERN_API_KEY: {KEY}\n'
        text = text[:i + len('refs:')] + new_block + rest[end_rel:]
    else:
        text = text.rstrip('\n') + f'\nrefs:\n  INTERN_API_KEY: {KEY}\n'
    open(P, 'w', encoding='utf-8').write(text)
    print(f'\n[WRITE] 已写入 {P}（备份 .bak-intern-{TS}）')

print('\n=== 写入后 refs 段（脱敏）===')
t2 = open(P, encoding='utf-8').read()
i2 = t2.find('refs:')
seg = t2[i2:i2 + 400]
for line in seg.split('\n'):
    m = re.match(r'^(\s*)([\w.\-]+):\s*(.+)$', line)
    if m and len(m.group(3)) > 12:
        print(f'{m.group(1)}{m.group(2)}: {m.group(3)[:6]}…{m.group(3)[-4:]}')
    else:
        print(line[:80])
