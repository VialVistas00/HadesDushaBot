$ErrorActionPreference = "Continue"
Write-Output "=== web profile 里的 llm 配置 ==="
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
Select-String -Path $patch -Pattern "llm|model|provider" -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== cordis.yml（bundle 层）==="
Get-Content "C:\Users\HPCT\.dsh\profiles\web\cordis.yml" -ErrorAction SilentlyContinue | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== DSH 已配置的 provider（从 credentials）==="
$cred = "C:\Users\HPCT\.dsh\.credentials.yaml"
if (Test-Path $cred) {
    Get-Content $cred | ForEach-Object { 
        if ($_ -match "^\s*(\w+):") { Write-Output ("  " + $matches[1]) }
    }
}
