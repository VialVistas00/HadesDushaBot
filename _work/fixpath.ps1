$ErrorActionPreference = "Continue"
$patchPath = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$c = Get-Content $patchPath -Raw -Encoding UTF8

# 把裸说明符换成 file:// 绝对路径
$old = 'name: "qq-agent-presets/qq-tool-restrict.mjs"'
$new = 'name: "file:///C:/qq-bridge/plugins/qq-agent-presets/qq-tool-restrict.mjs"'
if ($c.Contains($old)) {
    $c = $c.Replace($old, $new)
    Set-Content -Path $patchPath -Value $c -Encoding UTF8
    Write-Output "replaced_to_file_url"
} else {
    Write-Output "pattern_not_found"
}

Write-Output "=== 确认 ==="
Select-String -Path $patchPath -Pattern "qq-tool-restrict" | ForEach-Object { Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== 检查 qq-self-key.mjs 是否存在（tool-restrict 依赖它）==="
$dep = "C:\qq-bridge\plugins\qq-agent-presets\qq-self-key.mjs"
Write-Output ("  exists=" + (Test-Path $dep))
Get-ChildItem "C:\qq-bridge\plugins\qq-agent-presets" -File -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name) }
