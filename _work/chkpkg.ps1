$ErrorActionPreference = "Continue"
$nm = "C:\Users\HPCT\.dsh\profiles\node_modules"
Write-Output ("profile_node_modules_exists=" + (Test-Path $nm))
if (Test-Path $nm) {
    Get-ChildItem $nm -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.Name) }
    $target = Join-Path $nm "qq-agent-presets"
    Write-Output ("qq-agent-presets_exists=" + (Test-Path $target))
}
Write-Output ""
Write-Output "=== web profile package.json ==="
$pkg = "C:\Users\HPCT\.dsh\profiles\web\package.json"
if (Test-Path $pkg) { Get-Content $pkg -Raw | ForEach-Object { Write-Output $_ } }
