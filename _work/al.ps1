$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\al.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

$fix = @"
import json
P = r'D:\hades-kb\data\rarity_correct.json'
d = json.loads(open(P, encoding='utf-8').read())
for e in d['entries']:
    if e['id'] == 'val_yarn_correct':
        extra = ['阿里阿德涅的纱线', '纱线', 'Ariadne', 'yarn', '阿里阿德涅', '纱线效果', '纱线有什么用']
        cur = e.get('aliases') or []
        for a in extra:
            if a not in cur:
                cur.append(a)
        e['aliases'] = cur
open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
print('aliases added')
"@
$fix | Set-Content "C:\Users\HPCT\alfix.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\alfix.py" 2>&1)
$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 5)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
