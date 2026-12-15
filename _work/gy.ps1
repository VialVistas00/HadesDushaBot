$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$test = @"
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

d = json.loads(open(r'D:\hades-kb\index\dialogs.json', encoding='utf-8').read())

# 1) 对话库里这个 Event 有什么
ev = 'AchillesRevealsGuanYuAspect01'
items = d.get(ev)
print('===', ev, '===')
if items:
    print('条数:', len(items))
    for it in items:
        print(f"  [{it.get('speaker')}] {it.get('text','')[:120]}")
else:
    print('  (对话库为空)')

# 2) 库里所有 GuanYu 相关
print()
print('=== 库里所有 GuanYu 相关 Event ===')
for k in sorted(d):
    if 'GuanYu' in k:
        print(f'  {k}: {len(d[k])} 条')
"@
$test | Set-Content "C:\Users\HPCT\gy.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\gy.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\gy.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
