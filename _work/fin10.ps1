$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\fin10.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 5)
$lines += ""
$lines += "=== 分类检查 ==="
$chk = @"
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
lib = json.loads(open(r'D:\hades-kb\index\recipe_lib.json', encoding='utf-8').read())
h1 = lib['hades1']
hid = []
norm = []
for k, v in h1.items():
    a = v.get('answer') or ''
    t = v.get('title') or ''
    if '「' not in t: continue
    if '隐藏形态' in a: hid.append(t)
    elif '普通形态' in a: norm.append(t)
print('隐藏形态 %d:' % len(hid))
for x in sorted(hid): print('   ' + x)
print('普通形态 %d' % len(norm))
print('hades1 总:', len(h1))
"@
$chk | Set-Content "C:\Users\HPCT\chk_cls.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\chk_cls.py" 2>&1)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
