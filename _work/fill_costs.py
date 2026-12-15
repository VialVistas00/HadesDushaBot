# -*- coding: utf-8 -*-
"""批量补齐「库内条目缺数值」：从源码 Cost 表生成 data 覆盖条目。

支持两类来源：
  raw/hades2/Scripts/WorldUpgradeData.lua   -> kind 世界升级（坩埚咒语材料）
  raw/hades2/Scripts/WeaponShopData.lua     -> kind 武器/形态商店（形态兑换材料）

只处理「库里已存在、且当前缺数字」的条目；源码里找不到 Cost 的跳过并报告。
材料中文名取自 Game/Text/zh-CN/HelpText.zh-CN.sjson。

用法：
  python fill_costs.py            # 干跑，只报告
  python fill_costs.py --write    # 写 data/fill30_costs.json
"""
import os, io, sys, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KB = r'D:\hades-kb'
RAW2 = os.path.join(KB, 'raw', 'hades2')
LIB = os.path.join(KB, 'index', 'recipe_lib.json')
ZH = os.path.join(RAW2, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson')
OUT = os.path.join(KB, 'data', 'fill30_costs.json')
NK = {"武器/形态商店", "虚空之镜升级", "资源", "赏金", "世界升级"}

WRITE = '--write' in sys.argv


def load_zh_names():
    """资源 id -> 中文名（取不带后缀的最短条目）。"""
    t = open(ZH, encoding='utf-8', errors='replace').read()
    names = {}
    for m in re.finditer(r'Id = "(\w+)"\s*\n\s+DisplayName = "([^"{}]*)"', t):
        k, v = m.group(1), m.group(2).strip()
        if not v:
            continue
        if k not in names or len(v) < len(names[k]):
            names[k] = v
    return names


def split_blocks(path):
    """按顶层 `\\tName =` 切块，返回 [(name, start_line, block_text)]。"""
    text = open(path, encoding='utf-8', errors='replace').read()
    lines = text.split('\n')
    starts = []
    for i, l in enumerate(lines):
        m = re.match(r'^\t(\w+)\s*=\s*$', l)
        if m:
            starts.append((i, m.group(1)))
    out = []
    for idx, (i, name) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else len(lines)
        out.append((name, i + 1, '\n'.join(lines[i:end])))
    return out


def extract_cost(block):
    """从块里取 Cost 表 -> (dict, cost_key_offset, cost_end_offset)。

    offset 都是从块首（含）算起的 1-based 行号偏移，指向 `Cost =` 那一行与结尾 `}` 那一行。
    """
    m = re.search(r'\n\s+Cost\s*=\s*', block)
    if not m:
        return None, None, None
    key_off = block[:m.start() + 1].count('\n') + 1  # Cost 关键字所在行（块内相对行号）
    i = m.end()
    if i >= len(block) or block[i] != '{':
        return None, None
    depth = 0
    j = i
    while j < len(block):
        c = block[j]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                break
        j += 1
    inner = block[i + 1:j]
    cost = {}
    for km in re.finditer(r'(\w+)\s*=\s*(\d+)', inner):
        cost[km.group(1)] = int(km.group(2))
    end_off = block[:j].count('\n') + 1
    return (cost or None), key_off, end_off


def main():
    zh = load_zh_names()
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

    print(f'缺数值条目 {len(gaps)} 条')
    print()

    SOURCES = [
        ('WorldUpgradeData.lua', '世界升级'),
        ('WeaponShopData.lua', '武器/形态商店'),
    ]

    entries = []
    skipped = []
    for fn, kind_hint in SOURCES:
        p = os.path.join(RAW2, 'Scripts', fn)
        if not os.path.isfile(p):
            print('!! 缺文件', p)
            continue
        blocks = split_blocks(p)
        print(f'== {fn}: {len(blocks)} 个块')
        hit = 0
        for name, line, block in blocks:
            if name not in gaps:
                continue
            cost, off, end_off = extract_cost(block)
            if not cost:
                skipped.append((fn, name, '块内无 Cost'))
                continue
            g, r = gaps[name]
            parts = []
            flat = []
            for k, v in cost.items():
                cn = zh.get(k, k)
                parts.append(f'{cn} ×{v}')
                flat.append(f'▸ {cn} ×{v}（{k} = {v}）')
            cost_line = line + off - 1
            end_line = line + end_off - 1
            mat_line = f'{cost_line}-{end_line}'
            desc = (f'所需材料（源码 Cost 表，{fn}:{cost_line}-{end_line}）：'
                    + '、'.join(parts) + '。')
            entries.append({
                'id': name,
                'title': r.get('title') or name,
                'kind': r.get('kind'),
                'game': g,
                'aliases': (r.get('aliases') or [])[:20],
                'description': desc,
                'flat': flat,
                'sources': [f'Scripts/{fn}: {mat_line}（{name} 定义与 Cost 表）'],
                'tier': r.get('tier') or '',
            })
            hit += 1
        print(f'   命中并提取 {hit} 条')

    print()
    print(f'生成 {len(entries)} 条；跳过 {len(skipped)} 条')
    for s in skipped[:20]:
        print('   跳过:', s)

    # 仍未覆盖的
    covered = {e['id'] for e in entries}
    rest = [k for k in gaps if k not in covered]
    print(f'仍未覆盖 {len(rest)} 条:', rest[:40])

    if WRITE:
        json.dump({'entries': entries}, open(OUT, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=2)
        print('[WRITE]', OUT)
    else:
        print('（干跑；加 --write 落盘）')
        if entries:
            print()
            print('样例:')
            print(json.dumps(entries[0], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
