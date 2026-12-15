$ErrorActionPreference = "Continue"
$f = "C:\qq-bridge\src\bridge.js"
Write-Output "=== socialV2 相关配置键 ==="
Select-String -Path $f -Pattern "socialV2\??\.\w+|atMention|nameMention|questionWords|wakeOn" -ErrorAction SilentlyContinue |
    Select-Object -First 25 | ForEach-Object { Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim().Substring(0, [Math]::Min(110, $_.Line.Trim().Length))) }
