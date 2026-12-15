# -*- coding: utf-8 -*-
"""
把杜莎人格写进 DSH 真正读取的地方：~/.dsh/profiles/web/cordis.patch.yml
里 preset-hades-qa 段的内联 prefix。

（原来我以为源在 dsh/agent-presets/hades-qa/agent.cordis.yml，但 DSH 0.1.7
 只读 profile patch 里内联的那份副本，源文件要经 setup-dsh 生成才会同步。）
"""
import io, os, re, shutil, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PATCH = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
PERSONA_FILE = r'C:\Users\HPCT\dusa\persona.txt'

persona = open(PERSONA_FILE, encoding='utf-8').read().rstrip('\n')
lines = persona.splitlines()
print(f'新人格: {len(lines)} 行, {len(persona)} 字符')

src = open(PATCH, encoding='utf-8').read()
all_lines = src.splitlines()
print('patch 文件:', len(all_lines), '行')

# 1. 定位 preset-hades-qa 段
seg_start = next((i for i, l in enumerate(all_lines) if l.strip() == '# === hades-qa preset BEGIN ==='), None)
seg_end = next((i for i, l in enumerate(all_lines) if l.strip() == '# === hades-qa preset END ==='), None)
if seg_start is None or seg_end is None:
    sys.exit('找不到 hades-qa 段边界')
print(f'段范围: {seg_start+1} .. {seg_end+1}')

# 2. 段内找 prefix: 行
pre_idx = None
for i in range(seg_start, seg_end):
    if re.match(r'^\s*prefix:\s*\|[-+]?\s*$', all_lines[i]):
        pre_idx = i
        break
if pre_idx is None:
    sys.exit('段内找不到 prefix: |')

pre_indent = len(all_lines[pre_idx]) - len(all_lines[pre_idx].lstrip())
print(f'prefix 行 {pre_idx+1}, 缩进 {pre_indent}')

# 3. 它的内容 = 之后所有缩进 > pre_indent 的行
j = pre_idx + 1
while j < seg_end and (not all_lines[j].strip() or
                       len(all_lines[j]) - len(all_lines[j].lstrip()) > pre_indent):
    j += 1
print(f'旧 prefix 内容占 {j - pre_idx - 1} 行')

# 4. 重建
body_indent = ' ' * (pre_indent + 2)
new_block = [f'{" " * pre_indent}prefix: |'] + [body_indent + l if l.strip() else '' for l in lines]
out = all_lines[:pre_idx] + new_block + all_lines[j:]

# 5. 顺带更新 name / description
for i, l in enumerate(out):
    if i > len(out):
        break
    if re.match(r'^\s{8}name:\s*"Hades 资料问答', l):
        out[i] = '        name: "杜莎（冥府管家）"'
    elif re.match(r'^\s{8}description:\s*"专职《Hades》', l):
        out[i] = ('        description: "扮演《Hades》里的冥府首席管家杜莎。'
                  '用她的语气回答《Hades》《Hades II》的问题，答案查自游戏源码资料库并带出处；'
                  '冥府以外的事她本来就不懂。"')

bak = PATCH + '.bak-dusa-' + time.strftime('%Y%m%d-%H%M%S')
shutil.copy2(PATCH, bak)
print('备份 ->', os.path.basename(bak))

with open(PATCH, 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(out) + '\n')
print('已写入')

# 6. YAML 校验 + 抽回 prefix 检查
import yaml
d = yaml.safe_load(open(PATCH, encoding='utf-8'))
pres = None
for item in d:
    for row in (item.get('insert') or []) if isinstance(item, dict) else []:
        if isinstance(row, dict) and row.get('id') == 'preset-hades-qa':
            pres = row
if not pres:
    sys.exit('写入后校验失败：找不到 preset-hades-qa')

pre = pres['config']['plugins'][0]['config']['prefix']
print('\n校验 OK')
print('  preset id :', pres['config']['id'])
print('  name      :', pres['config']['name'])
print('  prefix 行 :', len(pre.splitlines()))
print('  首行      :', pre.splitlines()[0][:80])
print('  含「杜莎」:', '杜莎' in pre)
print('  含「资料库查询员」:', '资料库查询员' in pre)
