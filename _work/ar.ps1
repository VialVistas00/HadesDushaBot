$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\ariadne.txt"
$test = @"
import io, sys, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 1) 全库搜 Ariadne 相关
SD1 = r'D:\hades-kb\raw\hades1\Scripts'
TXT1 = r'D:\hades-kb\raw\hades1\Game\Text\zh-CN'

print('=== 中文文本里的阿里阿德涅 ===')
for fn in os.listdir(TXT1):
    if not fn.endswith('.sjson'): continue
    p = os.path.join(TXT1, fn)
    c = open(p, encoding='utf-8', errors='ignore').read()
    if 'Ariadne' in c:
        for m in re.finditer(r'Id\s*=\s*\"([^\"]*Ariadne[^\"]*)\"', c):
            print('  [%s] %s' % (fn, m.group(1)))

print()
print('=== 脚本里的 Ariadne ===')
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith('.lua'): continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding='utf-8', errors='ignore').read()
    if 'Ariadne' in c:
        n = c.count('Ariadne')
        print('  %s: %d 处' % (fn, n))
"@
$test | Set-Content "C:\Users\HPCT\ar.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\ar.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\ariadne.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
