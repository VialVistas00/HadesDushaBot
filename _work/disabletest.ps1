$ErrorActionPreference = "Continue"

# 临时把 preset 里的 qq-tool-restrict 禁用，验证它是否是元凶
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$bak = $patch + ".bak-presettest-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $patch $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $patch -Raw -Encoding UTF8

# 在 preset 内的 qq-tool-restrict 行后加 disabled: true
$old = @'
            - id: qq-tool-restrict
'@
$new = @'
            - id: qq-tool-restrict
              disabled: true
'@

if ($c.Contains($old)) {
    $c = $c.Replace($old, $new, 1)
    Set-Content -Path $patch -Value $c -Encoding UTF8
    Write-Output "disabled_qq_tool_restrict"
} else {
    Write-Output "pattern_not_found"
}

# 确认
Select-String -Path $patch -Pattern "qq-tool-restrict" -Context 0,2 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
