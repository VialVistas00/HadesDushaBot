$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\yf.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

# 删除旧的 rarity_correct.json（错误的 RarityBonus 解释）
$p = "D:\hades-kb\data\rarity_correct.json"
if (Test-Path $p) { Remove-Item $p -Force; $lines += "removed rarity_correct.json" }

# 重新合并
$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 5)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
