# -*- coding: utf-8 -*-
"""查看 hades-qa preset 的 prefix 现状与源目录，准备加入「无关话题不回复」规则。"""
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
t = open(P, encoding='utf-8').read()
i = t.find('preset-hades-qa')
print('=== profile 里 preset-hades-qa 起始行 ===')
print('  字符位置', i)
print(t[i - 20:i + 400])
print()

# 找 prefix 段
j = t.find('prefix:', i)
print('=== prefix 起始附近 ===')
print(t[j:j + 1200])
print()
print('=== prefix 里的规则标题（前 30 个 ##/【】）===')
seg = t[j:j + 30000]
for m in re.finditer(r'^\s*(【[^】]{2,40}】|##+\s*.{2,40})$', seg, re.M):
    print('   ', m.group(1).strip()[:60])

print()
print('=== 源目录 ===')
for base in (r'D:\qq-bridge\dsh\agent-presets\hades-qa', r'C:\qq-bridge\dsh\agent-presets\hades-qa'):
    if os.path.isdir(base):
        print(' ', base)
        for f in sorted(os.listdir(base)):
            fp = os.path.join(base, f)
            print('    ', f, ('<DIR>' if os.path.isdir(fp) else os.path.getsize(fp)))
