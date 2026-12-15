$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\last.txt"
$lines = @()

# 写一个补丁脚本处理剩余的字段名
$js = @"
# -*- coding: utf-8 -*-
import json, os, re
LIB = r'D:\hades-kb\index\recipe_lib.json'
T = {
  'RequiredAnyRoomsThisRun': '本局必须到过这些房间中任意一个',
  'RequiredAnyRoomsLastRun': '上一局到过这些房间中任意一个',
  'RequiredAnyRooms': '到过这些房间中任意一个即可',
  'RequiredBiomesThisRun': '本局必须到过这些区域',
  'RequiredFalseBiomesThisRun': '本局必须【没到过】这些区域',
  'RequiredAnyEncounters': '遭遇过下列任意一个即可',
  'RequiredFalseEncounters': '必须【没遭遇过】这些',
  'RequiredMinKills': '击杀数必须 >=',
  'RequiredMinBossKills': 'Boss 击杀数必须 >=',
}
lib = json.loads(open(LIB, encoding='utf-8').read())
n = 0
for g in lib:
    for rid, r in lib[g].items():
        f = r.get('flat')
        if not isinstance(f, list):
            continue
        out = []
        for line in f:
            if not isinstance(line, str):
                out.append(line); continue
            m = re.match(r'^(\s*)(?:[▸·])?\s*([A-Z][A-Za-z0-9_]*)\s*:\s*(.+)$', line)
            if m and m.group(2) in T:
                ind, fld, val = m.group(1), m.group(2), m.group(3)
                vals = '、'.join(x.strip() for x in val.split(',') if x.strip())
                out.append('%s▸ %s：%s' % (ind, T[fld], vals))
                n += 1
            else:
                out.append(line)
        r['flat'] = out
open(LIB, 'w', encoding='utf-8').write(json.dumps(lib, ensure_ascii=False))
print('[OK] 补充翻译 %d 处' % n)
"@
$js | Set-Content "C:\Users\HPCT\lastfix.py" -Encoding UTF8
$lines += ((& "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\lastfix.py" 2>&1) | Select-Object -First 3)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
