$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\switch_prov.txt"
$lines = @()

$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$bak = $patch + ".bak-deepseek-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $patch $bak -Force
$lines += ("backup=" + $bak)

$all = Get-Content $patch -Encoding UTF8

# 找到 providers: 行，在其后插入 deepseek 官方 provider
$outLines = New-Object System.Collections.Generic.List[string]
$inserted = $false
foreach ($line in $all) {
    $outLines.Add($line)
    if (-not $inserted -and $line -match "^(\s*)providers:\s*$") {
        $ind = $matches[1] + "  "
        $outLines.Add($ind + "deepseek:")
        $outLines.Add($ind + "  displayName: DeepSeek 官方")
        $outLines.Add($ind + "  apiKeyEnv: DEEPSEEK_API_KEY")
        $outLines.Add($ind + "  api: openai-completions")
        $outLines.Add($ind + "  baseURL: https://api.deepseek.com/v1")
        $outLines.Add($ind + "  models:")
        $outLines.Add($ind + "    - id: deepseek-chat")
        $outLines.Add($ind + "      name: deepseek-chat")
        $outLines.Add($ind + "    - id: deepseek-reasoner")
        $outLines.Add($ind + "      name: deepseek-reasoner")
        $inserted = $true
        $lines += "deepseek_provider_inserted"
    }
}

if (-not $inserted) {
    $lines += "PROVIDERS_ANCHOR_NOT_FOUND"
} else {
    [System.IO.File]::WriteAllLines($patch, $outLines, [System.Text.UTF8Encoding]::new($false))
    $lines += "patch_written"
}

$lines += ""
$lines += "=== 确认 ==="
$check = Get-Content $patch -Encoding UTF8
for ($i = 28; $i -lt [Math]::Min(48, $check.Count); $i++) {
    $lines += ("  " + ($i+1) + ": " + $check[$i])
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
