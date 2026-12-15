$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\imp2.txt"
$lines = @()
$p = "D:\hades-kb\tools\hades_kb_mcp.py"
$c = Get-Content $p -Raw -Encoding UTF8
if ($c -notmatch "^import re" -and $c -notmatch "\nimport re") {
    $c = $c.Replace("import json`r`nimport os, os, sys, urllib.request, urllib.parse, urllib.error", "import json`r`nimport os, os, sys, re, urllib.request, urllib.parse, urllib.error")
    if ($c -notmatch "import re") {
        $c = $c.Replace("import json`nimport os, os, sys, urllib.request", "import json`nimport os, os, sys, re, urllib.request")
    }
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    $lines += "patched"
} else {
    $lines += "already has re"
}
$arr = Get-Content $p -Encoding UTF8
for ($i = 13; $i -lt 18; $i++) { $lines += ("  L" + ($i+1) + ": " + $arr[$i]) }

# 语法检查
& "C:\Users\HPCT\tools\python\python.exe" -m py_compile $p 2>&1 | ForEach-Object { $lines += ("  " + $_) }
$lines += ("  compile_exit=" + $LASTEXITCODE)

# 直接测
$t = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import hades_kb_mcp as m
print(m.tool_source({'mode':'block','query':'AphroditeSecondaryTrait','game':'hades1'})[:1800])
"@
$t | Set-Content "C:\Users\HPCT\ts2.py" -Encoding UTF8
$lines += ""
$lines += (& "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\ts2.py" 2>&1)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
