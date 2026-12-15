$ErrorActionPreference = "Continue"
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
Write-Output ("patch_exists=" + (Test-Path $patch))
if (Test-Path $patch) {
    Write-Output "=== 当前内容 ==="
    Get-Content $patch -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_) }
}
Write-Output ""
Write-Output "=== web profile 其他文件 ==="
Get-ChildItem "C:\Users\HPCT\.dsh\profiles\web" -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name + "  " + $_.Length + "B") }
