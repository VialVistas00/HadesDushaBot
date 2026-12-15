$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\fixid.txt"
$lines = @()

$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$all = Get-Content $patch -Encoding UTF8

# 逐行替换（避免行尾符问题）
$new = New-Object System.Collections.Generic.List[string]
$changed = 0
foreach ($l in $all) {
    if ($l -match "^(\s*)- id: deepseek-chat\s*$") {
        $new.Add($matches[1] + "- id: deepseek-flash")
        $changed++
    } elseif ($l -match "^(\s*)name: deepseek-chat\s*$") {
        $new.Add($matches[1] + "name: deepseek-flash")
        $changed++
    } elseif ($l -match "^(\s*)- id: deepseek-reasoner\s*$") {
        $new.Add($matches[1] + "- id: deepseek-v4-pro")
        $changed++
    } elseif ($l -match "^(\s*)name: deepseek-reasoner\s*$") {
        $new.Add($matches[1] + "name: deepseek-v4-pro")
        $changed++
    } else {
        $new.Add($l)
    }
}

[System.IO.File]::WriteAllLines($patch, $new, [System.Text.UTF8Encoding]::new($false))
$lines += ("changed=" + $changed)

$lines += ""
$lines += "=== 确认 ==="
$check = Get-Content $patch -Encoding UTF8
for ($i = 29; $i -lt [Math]::Min(41, $check.Count); $i++) {
    $lines += ("  " + ($i+1) + ": " + $check[$i])
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
