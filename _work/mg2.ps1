$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\mg2.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 6)

# 把 MANAGE kind 加入武器形态，让 aspects_full 能生效
$lines += ""
$lines += "=== 检查 merge_faq 的 MANAGED_KINDS ==="
Select-String -Path "D:\hades-kb\tools\merge_faq.py" -Pattern "MANAGED_KINDS" | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
