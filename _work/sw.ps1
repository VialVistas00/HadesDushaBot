$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\sw.txt"
$lines = @()

# 1) 改名 model id 为官方真名（deepseek-chat -> deepseek-flash）
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$c = Get-Content $patch -Raw -Encoding UTF8
$c = $c.Replace("    - id: deepseek-chat`r`n      name: deepseek-chat", "    - id: deepseek-flash`r`n      name: deepseek-flash")
$c = $c.Replace("    - id: deepseek-reasoner`r`n      name: deepseek-reasoner", "    - id: deepseek-v4-pro`r`n      name: deepseek-v4-pro")
[System.IO.File]::WriteAllText($patch, $c, [System.Text.UTF8Encoding]::new($false))
$lines += "model_ids_fixed"

# 2) 切桥接的 provider / model
$cfgPath = "C:\qq-bridge\config.json"
$raw = Get-Content $cfgPath -Raw -Encoding UTF8
$raw = $raw -replace '"provider":\s*"[^"]*"', '"provider": "deepseek"'
$raw = $raw -replace '"model":\s*"[^"]*"', '"model": "deepseek-flash"'
[System.IO.File]::WriteAllText($cfgPath, $raw, [System.Text.UTF8Encoding]::new($false))
$lines += "bridge_switched"

$t = Get-Content $cfgPath -Raw | ConvertFrom-Json
$lines += ("  provider = " + $t.dsh.provider)
$lines += ("  model    = " + $t.dsh.model)

$lines += ""
$lines += "=== 确认 provider 段 ==="
$check = Get-Content $patch -Encoding UTF8
for ($i = 28; $i -lt [Math]::Min(42, $check.Count); $i++) {
    $lines += ("  " + ($i+1) + ": " + $check[$i])
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
