# -*- coding: utf-8 -*-
"""补齐「资源」类条目的获取途径：ResourceData.IconPath 分类 + HelpText 的 <id>_Details。

变量（{$Keywords.X} / {$ResourceData.X.Name}）会替换成 zh-CN 里的真实中文名。
只补「获取途径 + 用途 + 出处」，不虚构掉落数量。
用法：python fill_resources.py [--write]
"""
import os, io, sys, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KB = r'D:\hades-kb'
RAW2 = os.path.join(KB, 'raw', 'hades2')
S = os.path.join(RAW2, 'Scripts')
ZH = os.path.join(RAW2, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson')
LIB = os.path.join(KB, 'index', 'recipe_lib.json')
OUT = os.path.join(KB, 'data', 'fill30_resources.json')
WRITE = '--write' in sys.argv

TEXT = open(ZH, encoding='utf-8', errors='replace').read()


def disp(key):
    """zh-CN 里 Id=key 的 DisplayName。"""
    m = re.search(r'Id = "' + re.escape(key) + r'"[^}]{0,120}?DisplayName = "((?:[^"\\]|\\.)*)"', TEXT)
    return m.group(1) if m and m.group(1) else None


def field(key, fld='Description'):
    m = re.search(r'Id = "' + re.escape(key) + r'"[^}]{0,160}?' + fld + r' = "((?:[^"\\]|\\.)*)"', TEXT)
    return m.group(1) if m else None


def line_of(key):
    m = re.search(r'Id = "' + re.escape(key) + r'"', TEXT)
    return TEXT[:m.start()].count('\n') + 1 if m else None


def resolve_vars(txt):
    """把 {$Keywords.X} / {$ResourceData.X.Name} 换成中文名。"""
    def rep(m):
        expr = m.group(1)
        tail = expr.split('.')[-1]
        if tail == 'Name':
            key = expr.split('.')[1] if '.' in expr else expr
        else:
            key = tail
        v = disp(key)
        if not v and key.endswith('Plural'):
            v = disp(key[:-6])
        if not v and key == 'PickaxePointPlural':
            v = '矿藏'
        return v or ''
    return re.sub(r'\{\$([^}]*)\}', rep, txt or '')


def clean(txt):
    if not txt:
        return ''
    txt = resolve_vars(txt)
    txt = re.sub(r'\{[#!][^}]*\}', '', txt)
    txt = txt.replace('\\n', ' ').replace('·', ' ').strip()
    txt = re.sub(r'\s+', ' ', txt).strip()
    txt = re.sub(r'^[，、。]+', '', txt)
    return txt


def bold_parts(txt):
    return re.findall(r'\{#BoldFormat\}(.*?)\{#Prev\}', txt or '')


# ---- ResourceData 元信息 ----
res_src = open(os.path.join(S, 'ResourceData.lua'), encoding='utf-8', errors='replace').read()
res_lines = res_src.split('\n')
res_meta = {}
for i, l in enumerate(res_lines):
    m = re.match(r'^\t(\w+)\s*=\s*$', l)
    if not m:
        continue
    name = m.group(1)
    icon = None
    for j in range(i + 1, min(len(res_lines), i + 13)):
        mi = re.search(r'IconPath = "([^"]+)"', res_lines[j])
        if mi:
            icon = mi.group(1)
            break
    if icon:
        res_meta[name] = (icon.replace('\\\\', '\\'), i + 1)

# ---- 库内缺口 ----
NK = {"武器/形态商店", "虚空之镜升级", "资源", "赏金", "世界升级"}
lib = json.loads(open(LIB, encoding='utf-8').read())
gaps = {}
for g in lib:
    for rid, r in lib[g].items():
        if r.get('kind') not in NK:
            continue
        flat = r.get('flat')
        body = " ".join([
            r.get('description') or "",
            (" ".join(str(x) for x in flat) if isinstance(flat, list) else (str(flat) if flat else "")),
            " ".join((s.get('text') or '') for s in (r.get('steps') or []) if isinstance(s, dict)),
        ])
        if not body.strip() or not re.search(r'\d', body):
            gaps[rid] = (g, r)

res_gaps = {k: v for k, v in gaps.items()
            if v[1].get('kind') == '资源' or k in res_meta}
print(f'资源类缺口 {len(res_gaps)} 条（含库里 kind 被错标成「武器/形态商店」的 {sum(1 for k,v in res_gaps.items() if v[1].get("kind") != "资源")} 条）')

entries = []
for rid, (g, r) in sorted(res_gaps.items()):
    meta = res_meta.get(rid)
    det = field(rid + '_Details')
    flav = field(rid + '_Flavor')
    cn = disp(rid) or r.get('title') or rid
    if not det:
        print('  跳过（无 Details）:', rid)
        continue
    icon = meta[0] if meta else ''
    place = '、'.join(p for p in bold_parts(det) if p)
    if 'Ore' in icon:
        way = f'用月牙镐在{place}开采矿藏获得' if place else '开采矿藏获得'
    elif 'Plant' in icon:
        if '种植' in det:
            way = f'在{place}用对应种子种植获得' if place else '用种子种植获得'
        else:
            way = f'在{place}徒手采集获得' if place else '徒手采集获得'
    elif 'Boss' in icon:
        way = f'击败{place}的奖励' if place else '击败 Boss 的奖励'
    else:
        c = clean(det).rstrip('。')
        way = c if c else '（见游戏内说明）'
    use_raw = r.get('description') or ''
    # 防重入：正文若已是本脚本写的（含「获取途径：」），只取最后一个「用途：」到结尾分隔符那段
    if '获取途径：' in use_raw:
        use_raw = use_raw.rsplit('用途：', 1)[-1].split('。掉落量与概率')[0]
    use = clean(use_raw).rstrip('。')
    flat = [f'▸ 获取：{way}']
    if use:
        flat.append(f'▸ 用途：{use}。')
    if flav:
        flat.append(f'▸ 游戏内文案：{clean(flav)}')
    desc = f'{cn}（{rid}）获取途径：{way}。'
    if use:
        desc += f'用途：{use}。'
    desc += '掉落量与概率不在脚本侧（引擎权重决定），这里只记录可查证的部分。'
    srcs = [f'Game/Text/zh-CN/HelpText.zh-CN.sjson: {line_of(rid + "_Details")}（{rid}_Details 获取途径原文）']
    if meta:
        srcs.append(f'Scripts/ResourceData.lua: {meta[1]}（{rid} 定义，IconPath = {meta[0]}）')
    entries.append({
        'id': rid,
        'title': r.get('title') or cn,
        'kind': '资源',
        'game': g,
        'aliases': (r.get('aliases') or [])[:25],
        'description': desc,
        'flat': flat,
        'sources': srcs,
        'tier': r.get('tier') or '',
    })

print(f'生成 {len(entries)} 条')
for e in entries[:4]:
    print()
    print(json.dumps(e, ensure_ascii=False, indent=2))

if WRITE:
    json.dump({'entries': entries}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('[WRITE]', OUT)
else:
    print('（干跑；加 --write 落盘）')
