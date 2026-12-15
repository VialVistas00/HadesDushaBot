$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\rb.txt"
$lines = @()

# 备份当前 recipe_lib
Copy-Item "D:\hades-kb\index\recipe_lib.json" "D:\hades-kb\index\recipe_lib.json.before-rebuild" -Force
$lines += "backup_done"

$py = "C:\Users\HPCT\tools\python\python.exe"

$lines += ""
$lines += "=== 1) gen_recipes.py ==="
$r1 = & $py "D:\hades-kb\tools\gen_recipes.py" 2>&1
$lines += ($r1 | Select-Object -First 8)

$lines += ""
$lines += "=== 2) clean_recipe_junk.py ==="
$r2 = & $py "D:\hades-kb\tools\clean_recipe_junk.py" 2>&1
$lines += ($r2 | Select-Object -First 5)

$lines += ""
$lines += "=== 3) fix_weapon_names.py ==="
$r3 = & $py "D:\hades-kb\tools\fix_weapon_names.py" 2>&1
$lines += ($r3 | Select-Object -First 4)

$lines += ""
$lines += "=== 4) translate_raw_fields.py ==="
$r4 = & $py "D:\hades-kb\tools\translate_raw_fields.py" 2>&1
$lines += ($r4 | Select-Object -First 4)

$lines += ""
$lines += "=== 5) translate_batch2.py ==="
$r5 = & $py "D:\hades-kb\tools\translate_batch2.py" 2>&1
$lines += ($r5 | Select-Object -First 5)

$lines += ""
$lines += "=== 6) fix_bare_titles.py ==="
$r6 = & $py "D:\hades-kb\tools\fix_bare_titles.py" 2>&1
$lines += ($r6 | Select-Object -First 6)

$lines += ""
$lines += "=== 7) fix_unnamed.py ==="
$r7 = & $py "D:\hades-kb\tools\fix_unnamed.py" 2>&1
$lines += ($r7 | Select-Object -First 4)

$lines += ""
$lines += "=== 8) merge_faq.py ==="
$r8 = & $py "D:\hades-kb\tools\merge_faq.py" 2>&1
$lines += ($r8 | Select-Object -First 6)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
