$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\rem.txt"
$test = @"
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
lib = json.loads(open(r'D:\hades-kb\index\recipe_lib.json', encoding='utf-8').read())
r = lib['hades1']['SpearSpinTravel']
print('=== 月石之弓 出现在哪个字段 ===')
for k, v in r.items():
    s = str(v)
    if '月石之弓' in s:
        print(' 字段:', k)
        for line in s.split('\n'):
            if '月石之弓' in line:
                print('   ', line.strip()[:120])
print()
print('=== 裸 ID 行的原文 ===')
for line in (r.get('flat') or []):
    if 'AchillesMiscMeeting04' in line and '（' not in line:
        print('  repr:', repr(line))
"@
$test | Set-Content "C:\Users\HPCT\rem.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\rem.py" 2>&1
[System.IO.File]::WriteAllLines($out, $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
