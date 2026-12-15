$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\fixyarn.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

# 删除错误的 val_TemporaryBoonRarityTrait 条目
$del = @"
import json
LIB = r'D:\hades-kb\index\recipe_lib.json'
lib = json.loads(open(LIB, encoding='utf-8').read())
n = 0
for g in lib:
    for k in list(lib[g].keys()):
        if k.startswith('val_TemporaryBoonRarityTrait') or k == 'val_SuperTemporaryBoonRarityTrait':
            del lib[g][k]
            n += 1
open(LIB, 'w', encoding='utf-8').write(json.dumps(lib, ensure_ascii=False))
print('deleted', n)
"@
$del | Set-Content "C:\Users\HPCT\delyarn.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\delyarn.py" 2>&1)

# 合并新条目
$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 6)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
