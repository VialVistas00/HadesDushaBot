$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\rb2.txt"
$lines = @()

$env:HADES_KB_DIR = "D:\hades-kb"
$py = "C:\Users\HPCT\tools\python\python.exe"

$lines += "=== 1) gen_recipes ==="
$r1 = & $py "D:\hades-kb\tools\gen_recipes.py" 2>&1
$lines += ($r1 | Select-Object -Last 8)

$lines += ""
$lines += "=== 2) clean_recipe_junk ==="
$lines += ((& $py "D:\hades-kb\tools\clean_recipe_junk.py" 2>&1) | Select-Object -First 5)

$lines += ""
$lines += "=== 3) fix_weapon_names ==="
$lines += ((& $py "D:\hades-kb\tools\fix_weapon_names.py" 2>&1) | Select-Object -First 4)

$lines += ""
$lines += "=== 4) translate_raw_fields ==="
$lines += ((& $py "D:\hades-kb\tools\translate_raw_fields.py" 2>&1) | Select-Object -First 3)

$lines += ""
$lines += "=== 5) translate_batch2 ==="
$lines += ((& $py "D:\hades-kb\tools\translate_batch2.py" 2>&1) | Select-Object -First 5)

$lines += ""
$lines += "=== 6) fix_bare_titles ==="
$lines += ((& $py "D:\hades-kb\tools\fix_bare_titles.py" 2>&1) | Select-Object -First 5)

$lines += ""
$lines += "=== 7) fix_unnamed ==="
$lines += ((& $py "D:\hades-kb\tools\fix_unnamed.py" 2>&1) | Select-Object -First 4)

$lines += ""
$lines += "=== 8) merge_faq ==="
$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 6)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
